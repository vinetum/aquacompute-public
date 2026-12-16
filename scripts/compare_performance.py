"""Alternating, same-host HTTP control for investigating apparent regressions.

Start a base-revision app and the candidate with the SAME interpreter/dependencies
on separate ports, then provide their explicit URLs and process IDs. Does not
start/stop servers or modify source. CPU is /proc process tick delta, not a quota.
"""

import argparse
import hashlib
import json
import os
import statistics
from pathlib import Path

from verify_integration import audit, http, wait_for_health


def cpu(pid):
    fields = (Path("/proc") / str(pid) / "stat").read_text().split(") ", 1)[1].split()
    return (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline-url", required=True)
    p.add_argument("--candidate-url", required=True)
    p.add_argument(
        "--baseline-ref",
        default="f9f8082800346a39de1c1b8e1c169145dead737b",
        help="Label the actual checked-out baseline revision",
    )
    p.add_argument("--baseline-pid", required=True, type=int)
    p.add_argument("--candidate-pid", required=True, type=int)
    p.add_argument("--pairs", default=6, type=int, choices=range(3, 11))
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    servers = {
        "baseline": (a.baseline_url, a.baseline_pid),
        "candidate": (a.candidate_url, a.candidate_pid),
    }
    for url, _ in servers.values():
        wait_for_health(url)
    report = {
        "conditions": "Same-host, same-interpreter/dependencies, serial alternating AB/BA requests. One warm-up per server/case is excluded. CPU is process tick delta, not enforced CPU quota; not a production benchmark.",
        "baseline_commit": a.baseline_ref,
        "pairs": a.pairs,
        "cases": [],
    }
    for count, preset in [(300, "heatwave"), (2000, "capacity"), (2000, "typical")]:
        body = {
            "seed": 42,
            "job_count": count,
            "scenario": preset,
            "algorithms": ["local_first", "water_aware", "multi_objective"],
            "decision_limit": 50,
        }
        records = []
        fingerprint = None
        for index in range(a.pairs + 1):
            for label in (
                ["baseline", "candidate"]
                if index % 2 == 0
                else ["candidate", "baseline"]
            ):
                url, pid = servers[label]
                before = cpu(pid)
                status, raw, elapsed = http(url, "/api/compare", body)
                used = cpu(pid) - before
                assert status == 200
                data = json.loads(raw)
                audit(data)
                data.pop("timing")
                identity = hashlib.sha256(
                    json.dumps(
                        data, sort_keys=True, separators=(",", ":"), allow_nan=False
                    ).encode()
                ).hexdigest()
                assert fingerprint is None or identity == fingerprint, (
                    "Scientific control changed"
                )
                fingerprint = identity
                if index:
                    records.append(
                        {
                            "label": label,
                            "pair": index,
                            "http_ms": elapsed,
                            "process_cpu_ms": used * 1000,
                            "response_bytes": len(raw),
                        }
                    )
        summaries = {
            label: {
                key: statistics.median(r[key] for r in records if r["label"] == label)
                for key in ["http_ms", "process_cpu_ms"]
            }
            for label in servers
        }
        result = {
            "request": body,
            "samples": records,
            "medians": summaries,
            "candidate_to_baseline_http_ratio": summaries["candidate"]["http_ms"]
            / summaries["baseline"]["http_ms"],
            "candidate_to_baseline_cpu_ratio": summaries["candidate"]["process_cpu_ms"]
            / summaries["baseline"]["process_cpu_ms"],
            "scientific_fingerprint": fingerprint,
        }
        report["cases"].append(result)
        print(
            count,
            preset,
            summaries,
            "HTTP ratio",
            result["candidate_to_baseline_http_ratio"],
            flush=True,
        )
    a.output.write_text(json.dumps(report, indent=2) + "\n")
    print("PASS: alternating control and scientific identity; saved", a.output)


if __name__ == "__main__":
    main()
