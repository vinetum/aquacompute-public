"""Bounded cold/warm observations against an explicitly named container.

RESTARTS that container once per case. First comparison after process restart is
'cold'; this does not clear host filesystem caches or simulate a Render wake-up.
Do not run alongside browser/build jobs. Outputs failures instead of hiding them.
"""

import argparse
import hashlib
import json
import platform
import statistics
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from smoke_container import constraints
from verify_integration import audit, http, memory, wait_for_health


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:10001")
    parser.add_argument(
        "--container", required=True, help="Explicit test container to RESTART per case"
    )
    parser.add_argument(
        "--samples",
        type=int,
        choices=range(1, 6),
        default=3,
        help="Warm repetitions after first request",
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--stage06",
        type=Path,
        default=Path(__file__).resolve().parents[1]
        / "docs/verification/INTEGRATION_METRICS.json",
    )
    args = parser.parse_args()
    baseline = json.loads(args.stage06.read_text())
    previous = {
        (c["request"]["job_count"], c["request"]["scenario"]): c
        for c in baseline["cases"]
    }
    report = {
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_base_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "resource_constraints": constraints(args.container),
        "notes": [
            "Short local/CI observations, not Render, production throughput or real-world savings.",
            "Cold = first comparison after a process restart, host caches are not cleared.",
            "Elapsed includes HTTP and complete body read, excludes client scientific audit.",
            "Warm median excludes cold sample; Stage 06 mixed three samples without per-case restart. Host/base images/allocator differ, so ratios alone do not prove a code regression.",
            "VmHWM is cumulative process RSS high-water since this case restart, not total container memory.",
        ],
        "cases": [],
    }
    failures = []
    for count in [50, 300, 2000]:
        for preset in ["typical", "heatwave", "scarcity", "capacity"]:
            request = {
                "seed": 42,
                "job_count": count,
                "scenario": preset,
                "algorithms": ["local_first", "water_aware", "multi_objective"],
                "decision_limit": 50,
            }
            started = time.perf_counter()
            subprocess.run(
                ["docker", "restart", args.container], check=True, capture_output=True
            )
            wait_for_health(args.base_url)
            ready = (time.perf_counter() - started) * 1000
            samples = []
            identity = None
            for index in range(args.samples + 1):
                status, raw, elapsed = http(args.base_url, "/api/compare", request)
                row = {
                    "kind": "cold" if index == 0 else "warm",
                    "status": status,
                    "http_ms": elapsed,
                    "response_bytes": len(raw),
                }
                if status == 200:
                    data = json.loads(raw)
                    audit(data)
                    data.pop("timing")
                    fingerprint = hashlib.sha256(
                        json.dumps(
                            data, sort_keys=True, separators=(",", ":"), allow_nan=False
                        ).encode()
                    ).hexdigest()
                    assert identity is None or identity == fingerprint, "Replay changed"
                    identity = fingerprint
                    # Scientific values must match Stage 06 despite report-validation fixes.
                    assert (
                        fingerprint
                        == previous[(count, preset)]["scientific_fingerprint"]
                    ), "Scientific output changed from Stage 06"
                else:
                    row["error"] = json.loads(raw).get("error")
                    failures.append({"request": request, "sample": row})
                samples.append(row)
            warm = [
                s["http_ms"]
                for s in samples
                if s["kind"] == "warm" and s["status"] == 200
            ]
            median = statistics.median(warm) if warm else None
            case = {
                "request": request,
                "restart_to_health_ms": ready,
                "samples": samples,
                "warm_median_http_ms": median,
                "memory_after": memory(args.container),
                "scientific_fingerprint": identity,
                "stage06_median_http_ms": previous[(count, preset)]["median_http_ms"],
                "warm_ratio_to_stage06": median
                / previous[(count, preset)]["median_http_ms"]
                if median
                else None,
            }
            report["cases"].append(case)
            print(
                f"{count:4} {preset:8}: cold {samples[0]['http_ms']:.2f} ms, warm median {median}, statuses {[s['status'] for s in samples]}, memory {case['memory_after']}",
                flush=True,
            )
    report["failed_responses"] = failures
    report["gate"] = "PASS" if not failures else "FAIL"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    if failures:
        raise SystemExit(
            "FAIL: non-200 measurements recorded; investigate before acceptance"
        )
    print(
        "PASS: 12 cases, cold/warm scientific replay/constraints/accounting and Stage 06 fingerprints; saved",
        args.output,
    )


if __name__ == "__main__":
    main()
