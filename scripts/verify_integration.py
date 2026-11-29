"""Bounded live HTTP/scientific/resource verification for Stage 06.

Measurements are local observations, never Render or real-world savings claims.
Uses only the documented API. Optional Docker memory reads require CLI access.
"""

import argparse
import concurrent.futures
import hashlib
import heapq
import json
import math
import platform
import statistics
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.schemas import CompareResponse  # noqa: E402

RESOURCES = (
    "it_energy_kwh",
    "facility_energy_kwh",
    "direct_water_l",
    "indirect_water_l",
    "total_water_l",
    "carbon_kg_co2e",
    "electricity_cost_usd",
)


def close(left, right):
    assert math.isclose(left, right, rel_tol=1e-10, abs_tol=1e-10), (left, right)


def audit(data):
    """Independent dimensional, interval, conservation and ID-set checks."""
    CompareResponse.model_validate_json(json.dumps(data, allow_nan=False))
    jobs = {row["id"]: row for row in data["jobs"]}
    sites = {row["id"]: row for row in data["facilities"]}
    runs = [data["baseline"], data["water_aware"]]
    if data["multi_objective"]:
        runs.append(data["multi_objective"])
    assert len(jobs) == data["job_count"] and len(sites) == 8
    for run in runs:
        assert run["scenario_hash"] == data["scenario_hash"]
        assert {row["job_id"] for row in run["outcomes"]} == jobs.keys()
        assert len(run["outcomes"]) == len(jobs)
        accepted = [row for row in run["outcomes"] if row["status"] == "accepted"]
        assert len(accepted) == run["summary"]["jobs_completed"]
        timelines = {site: [] for site in sites}
        for row in run["outcomes"]:
            values = row["resources"]
            if row["status"] == "rejected":
                assert all(value == 0 for value in values.values())
                assert row["completion_min"] is None and row["facility_id"] is None
                continue
            job, site = jobs[row["job_id"]], sites[row["facility_id"]]
            close(values["it_energy_kwh"], job["energy_it_kwh"])
            close(values["facility_energy_kwh"], job["energy_it_kwh"] * site["pue"])
            close(
                values["direct_water_l"],
                job["energy_it_kwh"] * site["wue_l_per_kwh_it"],
            )
            close(
                values["indirect_water_l"],
                values["facility_energy_kwh"] * site["grid_water_l_per_kwh_facility"],
            )
            close(
                values["total_water_l"],
                values["direct_water_l"] + values["indirect_water_l"],
            )
            close(
                values["carbon_kg_co2e"],
                values["facility_energy_kwh"] * site["carbon_kg_per_kwh_facility"],
            )
            close(
                values["electricity_cost_usd"],
                values["facility_energy_kwh"] * site["usd_per_kwh_facility"],
            )
            close(
                row["completion_min"],
                job["arrival_min"] + job["duration_min"] + row["latency_ms"] / 60000,
            )
            assert job["arrival_min"] <= row["completion_min"] <= job["deadline_min"]
            assert row["latency_ms"] <= job["max_network_latency_ms"]
            assert (
                job["eligible_facility_ids"] is None
                or site["id"] in job["eligible_facility_ids"]
            )
            timelines[site["id"]].append(
                (job["arrival_min"], row["completion_min"], job["slots_required"])
            )
        for site_id, intervals in timelines.items():
            heap = []
            occupied = 0
            for start, end, slots in sorted(intervals):
                while heap and heap[0][0] <= start:
                    occupied -= heapq.heappop(heap)[1]
                occupied += slots
                assert occupied <= sites[site_id]["capacity_slots"]
                heapq.heappush(heap, (end, slots))
        for field in RESOURCES:
            total = run["summary"]["resources"][field]
            close(math.fsum(row["resources"][field] for row in run["outcomes"]), total)
            close(
                math.fsum(row["resources"][field] for row in run["by_facility"]), total
            )
        assert run["decisions_returned"] == min(
            data["parameters"]["decision_limit"], len(jobs)
        )
    left = {
        row["job_id"]: row for row in runs[0]["outcomes"] if row["status"] == "accepted"
    }
    for run, pair in zip(
        runs[1:], [data["comparison"], data["multi_objective_comparison"]]
    ):
        right = {
            row["job_id"]: row for row in run["outcomes"] if row["status"] == "accepted"
        }
        shared = left.keys() & right.keys()
        parity = left.keys() == right.keys()
        assert pair["service_parity"] == parity
        assert set(pair["shared_job_ids"]) == shared and pair[
            "shared_job_count"
        ] == len(shared)
        for side, rows in [("baseline", left), ("candidate", right)]:
            for field in RESOURCES:
                close(
                    pair["matched_job_totals"][side][field],
                    math.fsum(rows[job]["resources"][field] for job in shared),
                )
        if not parity:
            assert (
                pair["water_difference_l"] is None
                and pair["headline_total_water_change_pct"] is None
            )
        else:
            baseline = runs[0]["summary"]["resources"]["total_water_l"]
            candidate = run["summary"]["resources"]["total_water_l"]
            close(pair["water_difference_l"], baseline - candidate)
            if baseline:
                close(
                    pair["headline_total_water_change_pct"],
                    (baseline - candidate) / baseline * 100,
                )
            else:
                assert pair["headline_total_water_change_pct"] is None
    assert (
        data["units"]["total_water"] == "L"
        and data["units"]["facility_energy"] == "kWh"
    )
    assert data["units"]["carbon"] == "kgCO2e" and data["units"]["cost"] == "USD"


def memory(container):
    if not container:
        return None
    script = "import json; from pathlib import Path; lines=Path('/proc/1/status').read_text().splitlines(); print(json.dumps({k:int(next(line.split()[1] for line in lines if line.startswith(k+':')))*1024 for k in ['VmRSS','VmHWM']}))"
    try:
        value = subprocess.check_output(
            ["docker", "exec", container, "python", "-c", script],
            text=True,
            stderr=subprocess.PIPE,
        )
        return json.loads(value)
    except (subprocess.CalledProcessError, ValueError) as exc:
        return {"not_verified": str(exc)}


def http(base, path, body=None, timeout=30):
    encoded = json.dumps(body, allow_nan=False).encode() if body is not None else None
    started = time.perf_counter()
    request = Request(
        base + path,
        data=encoded,
        headers={
            "Accept": "application/json",
            **({"Content-Type": "application/json"} if encoded is not None else {}),
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            status, raw = response.status, response.read()
    except HTTPError as exc:
        status, raw = exc.code, exc.read()
    return status, raw, (time.perf_counter() - started) * 1000


def wait_for_health(base):
    deadline = time.perf_counter() + 20
    while time.perf_counter() < deadline:
        try:
            if http(base, "/api/health", timeout=1)[0] == 200:
                return
        except OSError:
            pass
        time.sleep(0.1)
    raise AssertionError("Health did not become available within 20 seconds")


def lifecycle(base, container):
    """Explicitly requested local restart/replay and overlapping admission check."""
    body = {
        "seed": 42,
        "job_count": 300,
        "scenario": "typical",
        "algorithms": ["local_first", "water_aware", "multi_objective"],
        "decision_limit": 50,
    }

    def result(payload):
        status, raw, _ = http(base, "/api/compare", payload)
        assert status == 200
        value = json.loads(raw)
        audit(value)
        value.pop("timing")
        return value

    before = result(body)
    started = time.perf_counter()
    subprocess.run(["docker", "restart", container], check=True, capture_output=True)
    wait_for_health(base)
    restart_ms = (time.perf_counter() - started) * 1000
    assert result(body) == before
    barrier = threading.Barrier(3)

    def concurrent_request(path, payload):
        barrier.wait(timeout=10)
        status, raw, elapsed = http(base, path, payload)
        if path == "/api/compare" and status == 200:
            audit(json.loads(raw))
        if status == 429:
            assert json.loads(raw)["error"]["code"] == "comparison_busy"
        return {
            "path": path,
            "status": status,
            "response_bytes": len(raw),
            "http_ms": elapsed,
        }

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        large = {**body, "job_count": 2000, "scenario": "capacity"}
        futures = [
            pool.submit(concurrent_request, "/api/compare", large),
            pool.submit(concurrent_request, "/api/compare", large),
            pool.submit(concurrent_request, "/api/health", None),
        ]
        responses = [future.result() for future in futures]
    assert sorted(row["status"] for row in responses[:2]) == [200, 429]
    assert responses[2]["status"] == 200
    print(
        "PASS: local Docker restart, scientific replay and overlapping 200/429 admission with responsive health",
        flush=True,
    )
    return {
        "restart_to_health_ms": restart_ms,
        "scientific_replay": "identical_excluding_timing",
        "concurrent_requests": responses,
        "note": "One local observation, not a Render cold start, soak test or throughput measurement.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:10000")
    parser.add_argument(
        "--container",
        help="Optional Docker container for kernel RSS/high-water snapshots",
    )
    parser.add_argument("--samples", type=int, default=3, choices=range(1, 6))
    parser.add_argument("--job-counts", type=int, nargs="+", default=[50, 300, 2000])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--verify-restart",
        action="store_true",
        help="After measurements, restart --container and check replay and overlapping admission",
    )
    args = parser.parse_args()
    if args.verify_restart and not args.container:
        parser.error("--verify-restart requires an explicit --container")
    if len(args.job_counts) > 3 or any(
        not 50 <= count <= 2000 for count in args.job_counts
    ):
        parser.error("Choose at most three workload sizes in 50..2000")
    base = args.base_url.rstrip("/")
    wait_for_health(base)
    status, raw, _ = http(base, "/api/metadata")
    assert status == 200
    metadata = json.loads(raw)
    status, schema, _ = http(base, "/api/openapi.json")
    assert status == 200 and json.loads(schema) == json.loads(
        (ROOT / "docs/openapi.json").read_text()
    )
    assert http(base, "/api/missing")[0] == http(base, "/assets/missing.js")[0] == 404
    assert http(base, "/experiment/replay")[0] == 200
    for invalid in [
        {"job_count": 2001},
        {"seed": -1},
        {"scenario": "unknown"},
        {"algorithms": ["local_first"]},
    ]:
        assert http(base, "/api/compare", invalid)[0] == 422
    report = {
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_base_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "base_url": base,
        "container": args.container,
        "limits": metadata["limits"],
        "notes": [
            "Local observations only; not Render, production throughput or real-world savings measurements.",
            "Elapsed samples include HTTP request and complete response read, excluding client JSON validation/audit.",
            "RSS is a kernel process snapshot; VmHWM is cumulative peak resident memory since service start, not a per-request allocation or container total.",
            "No forced GC or timing fabricated. Host activity and warm allocator state may affect results.",
        ],
        "initial_memory": memory(args.container),
        "cases": [],
    }
    if args.container:
        report["image_id"] = subprocess.check_output(
            ["docker", "inspect", "--format", "{{.Image}}", args.container], text=True
        ).strip()
        report["docker_environment"] = subprocess.check_output(
            [
                "docker",
                "info",
                "--format",
                "{{.ServerVersion}} {{.Driver}} cgroup-driver={{.CgroupDriver}} {{json .Warnings}}",
            ],
            text=True,
        ).strip()
    for count in sorted(set(args.job_counts)):
        for scenario in metadata["scenarios"]:
            body = {
                "seed": 42,
                "job_count": count,
                "scenario": scenario["id"],
                "algorithms": ["local_first", "water_aware", "multi_objective"],
                "decision_limit": 50,
            }
            previous = None
            samples = []
            for _ in range(args.samples):
                status, raw, elapsed = http(base, "/api/compare", body)
                assert status == 200, (count, scenario["id"], status, raw[:300])
                assert len(raw) <= metadata["limits"]["response_bytes_max"]
                data = json.loads(raw)
                audit(data)
                data.pop("timing")
                identity = hashlib.sha256(
                    json.dumps(
                        data, sort_keys=True, separators=(",", ":"), allow_nan=False
                    ).encode()
                ).hexdigest()
                assert previous is None or previous == identity, (
                    "Scientific replay changed"
                )
                previous = identity
                samples.append({"http_ms": elapsed, "response_bytes": len(raw)})
            case = {
                "request": body,
                "samples": samples,
                "median_http_ms": statistics.median(row["http_ms"] for row in samples),
                "memory_after": memory(args.container),
                "scientific_fingerprint": previous,
            }
            report["cases"].append(case)
            peak = case["memory_after"]
            peak_text = (
                f"{peak['VmHWM'] / 1048576:.2f} MiB cumulative HWM"
                if peak and "VmHWM" in peak
                else "memory NOT_VERIFIED"
            )
            print(
                f"PASS {count:4d} {scenario['id']:8s}: median {case['median_http_ms']:.2f} ms, {samples[0]['response_bytes']} bytes, {peak_text}",
                flush=True,
            )
    if args.verify_restart:
        report["lifecycle"] = lifecycle(base, args.container)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(
        f"PASS: live contracts, replay, units, physical constraints and job/site/matched accounting; saved {args.output}"
    )


if __name__ == "__main__":
    main()
