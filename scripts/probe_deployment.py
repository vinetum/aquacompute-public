"""Measure an owned local Docker container against a conservative Render Free proxy.

Use --require-limits on a cgroup v2 host. The default allows functional checks on
rootless Docker but omits inherited cgroup memory from the report.
"""

import argparse
import hashlib
import json
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from review_resources import save, snapshot
from smoke_container import docker, remove_owned
from verify_integration import audit, http, wait_for_health

PORT = 10002
BASE = f"http://127.0.0.1:{PORT}"
MEMORY = 512_000_000
MARKER = "synthetic-log-test-09"


def compare(body, expected, observations):
    status, raw, elapsed = http(BASE, "/api/compare", body)
    row = {"request": body, "status": status, "ms": elapsed, "bytes": len(raw)}
    observations.append(row)
    assert status == 200 and len(raw) <= 4 * 1024 * 1024, row
    data = json.loads(raw)
    audit(data)
    data.pop("timing")
    digest = hashlib.sha256(
        json.dumps(
            data, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()
    assert digest == expected[body["job_count"], body["scenario"]], (
        "Scientific replay changed"
    )
    row["scientific_fingerprint"] = digest


def probe(name, report, require_limits):
    wait_for_health(BASE)
    report["launch_to_health_ms"] = (time.perf_counter() - report.pop("started")) * 1000
    info = json.loads(docker("inspect", name).stdout)[0]
    first = snapshot(name)
    quota, period = first["cpu.max"].split()
    verified = (
        docker("info", "--format", "{{.CgroupDriver}}").stdout.strip()
        not in {"", "none"}
        and quota != "max"
        and int(quota) * 10 == int(period)
        and first["memory.max"] == str(MEMORY)
        and first["memory.swap.max"] == "0"
        and info["HostConfig"]["NanoCpus"] == 100_000_000
        and info["HostConfig"]["Memory"] == info["HostConfig"]["MemorySwap"] == MEMORY
    )
    report["limits"] = "VERIFIED" if verified else "NOT_VERIFIED"
    report["kernel"] = {
        key: first[key] for key in ("cpu.max", "memory.max", "memory.swap.max")
    }
    if require_limits and not verified:
        raise RuntimeError("The requested cgroup limits were not enforced")
    assert (
        info["HostConfig"]["ReadonlyRootfs"] and info["Config"]["User"] == "10001:10001"
    )
    image = json.loads(docker("image", "inspect", info["Image"]).stdout)[0]
    assert (image["Os"], image["Architecture"]) == ("linux", "amd64")
    report.update(image_id=info["Image"], image_bytes=image["Size"])

    def measure(phase):
        sample = snapshot(name)
        record = {key: sample[key] for key in ("VmRSS", "VmHWM", "open_fds")}
        if verified:
            for key in ("memory.current", "memory.peak", "memory.events"):
                record[key] = sample[key]
            events = dict(line.split() for line in sample["memory.events"].splitlines())
            assert int(sample["memory.peak"]) <= MEMORY
            assert all(int(events[k]) == 0 for k in ("oom", "oom_kill", "max")), events
        report[phase] = record

    previous = json.loads(
        (
            Path(__file__).resolve().parents[1]
            / "docs/verification/INTEGRATION_METRICS.json"
        ).read_text()
    )
    expected = {
        (c["request"]["job_count"], c["request"]["scenario"]): c[
            "scientific_fingerprint"
        ]
        for c in previous["cases"]
    }
    measure("startup")
    rows = report["comparisons"] = []
    for jobs, preset in [
        (300, "typical"),
        (2000, "typical"),
        (2000, "heatwave"),
        (2000, "scarcity"),
        (2000, "capacity"),
    ]:
        request = {
            "job_count": jobs,
            "scenario": preset,
            "seed": 42,
            "decision_limit": 50,
            "algorithms": ["local_first", "water_aware", "multi_objective"],
        }
        for _ in range(3 if preset == "typical" else 1):
            compare(request, expected, rows)
    measure("after_matrix")
    assert http(BASE, "/api/health?probe=" + MARKER)[0] == 200
    assert http(BASE, "/api/compare", {"seed": MARKER})[0] == 422
    assert http(BASE, "/api/compare", {"seed": "a" * 16384})[0] == 413
    with ThreadPoolExecutor(max_workers=1) as pool:
        active = pool.submit(compare, request, expected, rows)
        time.sleep(0.15)
        busy, raw, _ = http(BASE, "/api/compare", {"job_count": 50})
        assert busy == 429 and json.loads(raw)["error"]["code"] == "comparison_busy"
        status, _, elapsed = http(BASE, "/api/health", timeout=5)
        assert status == 200 and elapsed < 5000
        report.update(busy_status=busy, concurrent_health_ms=elapsed)
        assert not active.done(), "No in-flight request at shutdown"
        started = time.perf_counter()
        docker("stop", "--timeout", "30", name)
        active.result()
        report["shutdown_ms"] = (time.perf_counter() - started) * 1000
    state = json.loads(docker("inspect", name).stdout)[0]["State"]
    assert not state["OOMKilled"] and state["ExitCode"] in (0, 143)
    log = docker("logs", name)
    logs = log.stderr + log.stdout
    assert "Application shutdown complete" in logs and "Traceback" not in logs
    assert MARKER not in logs
    report.update(
        exit_code=state["ExitCode"], shutdown_complete=True, log_canary_absent=True
    )
    started = time.perf_counter()
    docker("start", name)
    wait_for_health(BASE)
    report["restart_to_health_ms"] = (time.perf_counter() - started) * 1000
    compare(request, expected, rows)
    measure("after_restart")
    report["functional"] = "PASS"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--require-limits", action="store_true")
    args = parser.parse_args()
    nonce = uuid.uuid4().hex
    name = "aqua-readiness-" + nonce
    report = {
        "functional": "INCOMPLETE",
        "requested": {"cpu": 0.1, "memory_bytes": MEMORY, "swap_bytes": 0},
        "scope": "Local Docker proxy. Startup includes docker run. Cgroup peaks include observer and apply only to the current incarnation. HTTP through body read excludes client audit.",
    }
    try:
        report["started"] = time.perf_counter()
        docker(
            "run",
            "-d",
            "--read-only",
            "--name",
            name,
            "--label",
            "org.aquacompute.qa-run=" + nonce,
            "--cpus=0.1",
            f"--memory={MEMORY}",
            f"--memory-swap={MEMORY}",
            "-p",
            f"127.0.0.1:{PORT}:10000",
            args.image,
        )
        probe(name, report, args.require_limits)
        print(
            "PASS: default port, replay, health, busy, SIGTERM drain, log privacy, restart. Limits",
            report["limits"],
        )
    finally:
        save(report, args.output)
        remove_owned(name, nonce)


if __name__ == "__main__":
    main()
