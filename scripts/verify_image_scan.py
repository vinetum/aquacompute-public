"""Fail closed on incomplete Trivy evidence or any HIGH/CRITICAL image finding.

Scan all severities and packages first. No advisory ignore list or VEX waiver.
Also require the final image to contain every pinned Python runtime dependency.
"""

import argparse
import json
import re
from collections import Counter
from pathlib import Path


def normalized(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def locked_versions(path):
    # Join pip continuations so a hash-bearing requirement cannot disappear
    # from the set of distributions the runtime scan must cover.
    pins = {}
    for line in path.read_text().replace("\\\n", " ").splitlines():
        line = line.partition("#")[0].strip()
        if not line:
            continue
        match = re.fullmatch(
            r"([\w.-]+)==([\w.+-]+)(?:\s+--hash=sha256:[0-9a-f]{64})*", line
        )
        if not match or normalized(match[1]) in pins:
            raise ValueError("Unsupported or duplicate runtime lock entry")
        pins[normalized(match[1])] = match[2]
    return pins


def assess(report, expected, image_id):
    metadata = report.get("Metadata", {})
    os = metadata.get("OS", {})
    results = report.get("Results", [])
    if metadata.get("ImageID") != image_id:
        raise ValueError("Scan identity does not match the production image")
    if not os.get("Family") or not os.get("Name") or os.get("EOSL"):
        raise ValueError("Missing or unsupported OS coverage")
    os_results = [r for r in results if r.get("Class") == "os-pkgs"]
    if not any(r.get("Packages") for r in os_results):
        raise ValueError("Missing installed OS package inventory")
    python = {
        normalized(p["Name"]): p["Version"]
        for r in results
        if r.get("Class") == "lang-pkgs" and r.get("Type") == "python-pkg"
        for p in r.get("Packages", [])
    }
    if not expected or any(python.get(k) != v for k, v in expected.items()):
        raise ValueError("Python scan does not cover every locked runtime version")
    findings = [v for r in results for v in (r.get("Vulnerabilities") or [])]
    severities = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN")
    if any(v.get("Severity") not in severities for v in findings):
        raise ValueError("Unrecognized finding severity")
    counts = Counter(v["Severity"] for v in findings)
    blocked = [v for v in findings if v["Severity"] in {"HIGH", "CRITICAL"}]
    return {
        "image_id": image_id,
        "os": os,
        "counts": {s: counts[s] for s in severities},
        "locked_python_packages_verified": len(expected),
        "blocking_ids": sorted({v["VulnerabilityID"] for v in blocked}),
        "gate": "FAIL" if blocked else "PASS",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--image-id", required=True)
    parser.add_argument(
        "--requirements", type=Path, default=Path("backend/requirements.txt")
    )
    args = parser.parse_args()
    result = assess(
        json.loads(args.report.read_text()),
        locked_versions(args.requirements),
        args.image_id,
    )
    print(json.dumps(result, indent=2))
    if result["gate"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
