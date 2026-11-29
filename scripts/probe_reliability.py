"""Stage 07 live slow-body, disconnected-client, admission and recovery probe."""

import argparse
import json
import socket
import time
from pathlib import Path
from urllib.parse import urlparse

from verify_integration import audit, http, wait_for_health, lifecycle


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base-url", default="http://127.0.0.1:10001")
    p.add_argument(
        "--container", required=True, help="Explicit container for restart/replay probe"
    )
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    wait_for_health(a.base_url)
    target = urlparse(a.base_url)
    address = (target.hostname, target.port or 80)
    if target.scheme != "http" or target.hostname not in {"127.0.0.1", "localhost"}:
        p.error("Use a local HTTP test service")
    report = {
        "note": "Bounded local/CI observations; no Render, throughput or hard preemption claim."
    }
    with socket.create_connection(address, timeout=8) as sock:
        sock.sendall(
            b"POST /api/compare HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: 1000\r\nConnection: close\r\n\r\n{"
        )
        started = time.perf_counter()
        status, _, health_ms = http(a.base_url, "/api/health")
        assert status == 200
        raw = sock.recv(8192)
        assert b" 408 " in raw.split(b"\r\n", 1)[0], raw[:150]
        report["slow_body"] = {
            "status": 408,
            "elapsed_ms": (time.perf_counter() - started) * 1000,
            "health_during_receive_ms": health_ms,
        }
    # Admit a genuine bounded comparison, verify busy, then close its HTTP socket.
    body = json.dumps(
        {
            "job_count": 2000,
            "algorithms": ["local_first", "water_aware", "multi_objective"],
            "decision_limit": 0,
        }
    ).encode()
    sock = socket.create_connection(address, timeout=4)
    try:
        header = f"POST /api/compare HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode()
        sock.sendall(header + body)
        time.sleep(0.1)  # bounded coordination, not an invented execution measurement
        status, _, _ = http(a.base_url, "/api/compare", {"job_count": 50})
        assert status == 429
    finally:
        sock.close()
    status, _, _ = http(a.base_url, "/api/compare", {"job_count": 50})
    assert status == 429, "Permit released while disconnected worker remained active"
    assert http(a.base_url, "/api/health")[0] == 200
    started = time.perf_counter()
    statuses = []
    for _ in range(150):
        status, raw, _ = http(a.base_url, "/api/compare", {"job_count": 50})
        statuses.append(status)
        if status == 200:
            audit(json.loads(raw))
            break
        assert status == 429
        time.sleep(0.1)
    else:
        raise AssertionError("Service did not recover from disconnected caller")
    report["disconnected_client"] = {
        "busy_after_disconnect": 429,
        "subsequent_statuses": statuses,
        "recovery_observation_ms": (time.perf_counter() - started) * 1000,
    }
    report["restart_and_concurrency"] = lifecycle(a.base_url, a.container)
    a.output.write_text(json.dumps(report, indent=2) + "\n")
    print(
        "PASS: actual 408/healthy slow body, cancelled caller holds permit, recovery, restart replay and 200/429 admission; saved",
        a.output,
    )


if __name__ == "__main__":
    main()
