"""Stage 07 production container checks with explicit resource-limit evidence.

Owns only a new explicitly named test container. It stops/removes it by default;
--keep-running leaves it for the benchmark/browser commands. No Render calls.
"""

import argparse
import json
import subprocess
import time
import uuid
from pathlib import Path

from verify_integration import audit, http, wait_for_health


def docker(*args, check=True):
    return subprocess.run(
        ["docker", *args], text=True, capture_output=True, check=check
    )


def remove_owned(name, nonce):
    probe = docker("inspect", name, check=False)
    if probe.returncode:
        return
    info = json.loads(probe.stdout)[0]
    if (info["Config"].get("Labels") or {}).get("org.aquacompute.qa-run") != nonce:
        raise RuntimeError("Container ownership changed; preserving it")
    docker("rm", "-f", name)


def constraints(container):
    info = json.loads(docker("inspect", container).stdout)[0]
    source = """import json
from pathlib import Path
out={}
for name in ['cpu.max','memory.max','memory.swap.max','memory.peak']:
 p=Path('/sys/fs/cgroup')/name
 out[name]=p.read_text().strip() if p.exists() else None
print(json.dumps(out))
"""
    kernel = json.loads(docker("exec", container, "python", "-c", source).stdout)
    driver = docker("info", "--format", "{{.CgroupDriver}}").stdout.strip()
    cpu = kernel.get("cpu.max")
    cpu_ok = bool(
        cpu
        and cpu.split()[0] != "max"
        and int(cpu.split()[0]) / int(cpu.split()[1]) == 0.5
    )
    enforced = (
        driver not in {"none", ""}
        and kernel.get("memory.max") == "536870912"
        and kernel.get("memory.swap.max") == "0"
        and cpu_ok
    )
    return {
        "requested": {"cpu_cores": 0.5, "ram_bytes": 536870912, "swap_bytes": 0},
        "status": "VERIFIED" if enforced else "NOT_VERIFIED",
        "kernel": kernel,
        "kernel_scope": "container"
        if enforced
        else "inherited or unverified; not application memory/CPU limits",
        "cgroup_driver": driver,
        "docker_config": {
            k: info["HostConfig"][k]
            for k in ["Memory", "MemorySwap", "NanoCpus", "ReadonlyRootfs"]
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True)
    parser.add_argument("--name", default="aquacompute-qa")
    parser.add_argument("--port", type=int, default=10001)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--request-limits", action="store_true")
    parser.add_argument(
        "--require-limits",
        action="store_true",
        help="Fail if actual kernel limits are not verified (for capable CI hosts)",
    )
    parser.add_argument("--keep-running", action="store_true")
    args = parser.parse_args()
    if args.require_limits and not args.request_limits:
        parser.error("--require-limits requires --request-limits")
    if not 1024 <= args.port <= 65535:
        parser.error("Use an unreserved port >=1024")
    if docker("inspect", args.name, check=False).returncode == 0:
        parser.error("Container already exists; preserve it and choose another --name")
    base = f"http://127.0.0.1:{args.port}"
    nonce = uuid.uuid4().hex
    launch = [
        "run",
        "-d",
        "--name",
        args.name,
        "--read-only",
        "--label",
        "org.aquacompute.qa-run=" + nonce,
        "-p",
        f"127.0.0.1:{args.port}:{args.port}",
        "-e",
        f"PORT={args.port}",
    ]
    bounded = (
        ["--cpus=.5", "--memory=512m", "--memory-swap=512m"]
        if args.request_limits
        else []
    )
    started = time.perf_counter()
    attempt = docker(*launch, *bounded, args.image, check=False)
    limitation = None
    if attempt.returncode and bounded:
        limitation = attempt.stderr.strip()[:1500]
        print(
            "NOT_VERIFIED: requested CPU/RAM cgroups unavailable; explicit unbounded fallback for functional checks",
            flush=True,
        )
        # Failed Docker creation can leave this script's own stopped container.
        remove_owned(args.name, nonce)
        attempt = docker(*launch, args.image, check=False)
    if attempt.returncode:
        raise RuntimeError(attempt.stderr[:1500])
    complete = False
    try:
        wait_for_health(base)
        startup_ms = (time.perf_counter() - started) * 1000
        limits = constraints(args.name)
        limits["attempt_error"] = limitation
        print("Kernel resource limits:", limits["status"], limits["kernel"], flush=True)
        if args.require_limits:
            assert limits["status"] == "VERIFIED", limits
        info = json.loads(docker("inspect", args.name).stdout)[0]
        runtime = json.loads(
            docker(
                "exec",
                args.name,
                "python",
                "-c",
                "import os,json,shutil,importlib.util; from pathlib import Path; print(json.dumps({'uid':os.getuid(),'cmdline':Path('/proc/1/cmdline').read_bytes().replace(bytes([0]),b' ').decode(),'node':shutil.which('node'),'pip':shutil.which('pip'),'pip_module':bool(importlib.util.find_spec('pip')),'source_writable':os.access('/app/backend/app/main.py',os.W_OK),'build_ca_exists':Path('/run/secrets/proxy_ca').exists()}))",
            ).stdout
        )
        assert (
            runtime["uid"] == 10001
            and "--workers 1" in runtime["cmdline"]
            and runtime["node"] is None
            and runtime["pip"] is None
            and not runtime["pip_module"]
        )
        assert not runtime["source_writable"] and not runtime["build_ca_exists"]
        assert info["HostConfig"]["ReadonlyRootfs"]
        # Existing foundation smoke checks HTML, both compiled assets and JSON 404s.
        subprocess.run(
            [
                __import__("sys").executable,
                str(Path(__file__).with_name("smoke_foundation.py")),
                "--base-url",
                base,
            ],
            check=True,
        )
        for path in ["/%00", "/assets/%00", "/" + "x" * 300, "/assets/" + "x" * 300]:
            status, raw, _ = http(base, path)
            assert status == 404 and json.loads(raw)["error"]["code"] == "http_404"
        assert http(base, "/experiment/replay")[0] == 200
        for path in ["/api/health", "/api/metadata", "/api/openapi.json"]:
            assert http(base, path)[0] == 200
        request = {
            "seed": 42,
            "job_count": 50,
            "algorithms": ["local_first", "water_aware", "multi_objective"],
            "decision_limit": 50,
        }
        responses = []
        for _ in range(2):
            status, raw, _ = http(base, "/api/compare", request)
            assert status == 200
            data = json.loads(raw)
            audit(data)
            data.pop("timing")
            responses.append(data)
        assert responses[0] == responses[1]
        # Runtime HTTP framing rejects ambiguous lengths before request parsing.
        import socket

        with socket.create_connection(("127.0.0.1", args.port), timeout=3) as sock:
            sock.sendall(
                b"POST /api/compare HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: 2\r\nContent-Length: 3\r\nConnection: close\r\n\r\n{}"
            )
            framing = sock.recv(4096).split(b"\r\n", 1)[0].decode()
            assert "400" in framing, framing
        assert http(base, "/api/health")[0] == 200
        report = {
            "image": args.image,
            "image_id": info["Image"],
            "container": args.name,
            "base_url": base,
            "local_launch_to_health_ms": startup_ms,
            "runtime": runtime,
            "resource_constraints": limits,
            "framing_response": framing,
            "functional_smoke": "PASS",
            "notes": [
                "Local/CI Docker evidence only; no Render deployment or plan validation.",
                "Requested flags and Docker config alone do not prove kernel enforcement.",
                "A .5 CPU / 512 MiB no-swap profile is a controlled small-instance test, not a claim about current Render Free specs.",
            ],
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n")
        complete = True
        print(
            "PASS: production container, paths, non-root/read-only/single worker, real replay/accounting and malformed framing; saved",
            args.output,
        )
    finally:
        if not (complete and args.keep_running):
            remove_owned(args.name, nonce)


if __name__ == "__main__":
    main()
