"""Bounded Stage 08 sustained/slow-reader observations against an owned local container.

This is not a throughput, cold-start, production or denial-of-service proof.
Kernel memory is attributable only when the exact container cgroup is verified.
The short docker-exec observer also contributes to that cgroup's memory.
"""

import argparse
import hashlib
import json
import socket
import subprocess
import time
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen


def snapshot(container):
    code = """import json;from pathlib import Path
out={};root=Path('/sys/fs/cgroup')
for name in ['cpu.max','memory.max','memory.swap.max','memory.current','memory.peak','memory.events','memory.stat']:
 p=root/name;out[name]=p.read_text().strip() if p.exists() else None
for line in Path('/proc/1/status').read_text().splitlines():
 if line.startswith(('VmRSS:','VmHWM:')):
  k,v=line.split(':',1);out[k]=v.strip()
out['open_fds']=len(list(Path('/proc/1/fd').iterdir()))
print(json.dumps(out))
"""
    return json.loads(
        subprocess.check_output(
            ["docker", "exec", container, "python", "-c", code], timeout=10
        )
    )


def save(report, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--container", required=True)
    parser.add_argument("--base-url", default="http://127.0.0.1:10001")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--require-limits", action="store_true")
    args = parser.parse_args()
    target = urlparse(args.base_url)
    if target.scheme != "http" or target.hostname not in {"localhost", "127.0.0.1"}:
        parser.error("Use only an owned local HTTP test container")
    report = {
        "note": __doc__,
        "before": snapshot(args.container),
        "timing_scope": "Warm sequential HTTP wall time through complete response read; excludes client replay audit. No cold, tail-latency or throughput claim.",
        "sustained": [],
        "slow_readers": [],
    }
    before = report["before"]
    quota = (before["cpu.max"] or "").split()
    enforced = (
        len(quota) == 2
        and quota[0] != "max"
        and int(quota[0]) / int(quota[1]) == 0.5
        and before["memory.max"] == "536870912"
        and before["memory.swap.max"] == "0"
    )
    report["container_profile_verified"] = enforced
    report["kernel_memory_attribution"] = (
        "Exact limited container cgroup, including observer and page/socket cache"
        if enforced
        else "NOT_VERIFIED: inherited parent cgroup; do not attribute its memory to AquaCompute"
    )
    save(report, args.output)
    if args.require_limits and not enforced:
        raise RuntimeError("Required kernel-enforced container profile is unavailable")
    body = json.dumps(
        {
            "seed": 42,
            "job_count": 2000,
            "decision_limit": 50,
            "algorithms": ["local_first", "water_aware", "multi_objective"],
        }
    ).encode()
    expected = None
    for index in range(20):
        started = time.perf_counter()
        with urlopen(
            Request(
                args.base_url + "/api/compare",
                data=body,
                headers={"Content-Type": "application/json"},
            ),
            timeout=20,
        ) as response:
            raw = response.read()
            assert response.status == 200
        elapsed_ms = (time.perf_counter() - started) * 1000
        payload = json.loads(raw)
        # Observational timing is the only permitted replay difference.
        payload.pop("timing")
        fingerprint = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()
        expected = expected or fingerprint
        assert fingerprint == expected, "Scientific replay differs"
        report["sustained"].append(
            {
                "index": index + 1,
                "elapsed_ms": elapsed_ms,
                "response_bytes": len(raw),
                "fingerprint": fingerprint,
            }
        )
        save(report, args.output)
    report["after_sustained"] = snapshot(args.container)
    save(report, args.output)
    clients = []
    try:
        for index in range(8):
            client = socket.socket()
            clients.append(client)
            client.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1024)
            client.settimeout(20)
            client.connect((target.hostname, target.port or 80))
            client.sendall(
                (
                    f"POST /api/compare HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\nConnection: keep-alive\r\n\r\n"
                ).encode()
                + body
            )
            header = b""
            while not header.endswith(b"\r\n\r\n"):
                chunk = client.recv(1)
                assert chunk, "Connection closed before response header"
                header += chunk
                assert len(header) < 8192
            assert b" 200 " in header.split(b"\r\n", 1)[0]
            report["slow_readers"].append(
                {
                    "index": index + 1,
                    "status": 200,
                    "snapshot": snapshot(args.container),
                }
            )
            save(report, args.output)
        time.sleep(6)  # Observe beyond Uvicorn's five-second keepalive interval.
        report["after_hold"] = snapshot(args.container)
    finally:
        for client in clients:
            client.close()
        save(report, args.output)
    with urlopen(args.base_url + "/api/health", timeout=5) as response:
        assert response.status == 200
    with urlopen(
        Request(
            args.base_url + "/api/compare",
            data=body,
            headers={"Content-Type": "application/json"},
        ),
        timeout=20,
    ) as response:
        assert response.status == 200
        assert len(response.read()) <= 4 * 1024 * 1024
    report["after_recovery"] = snapshot(args.container)
    report["recovery"] = "PASS: health and subsequent maximum comparison"
    save(report, args.output)
    print(
        "PASS: 20 maximum repeated requests, eight slow readers, health/recovery; limits verified:",
        enforced,
    )


if __name__ == "__main__":
    main()
