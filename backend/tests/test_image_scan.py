"""Invented scanner reports exercise a non-waivable, coverage-checked CI gate."""

from copy import deepcopy

import pytest

from scripts.verify_image_scan import assess, locked_versions


def report():
    return {
        "Metadata": {
            "ImageID": "sha256:test",
            "OS": {"Family": "wolfi", "Name": "test"},
        },
        "Results": [
            {"Class": "os-pkgs", "Packages": [{"Name": "libc", "Version": "1"}]},
            {
                "Class": "lang-pkgs",
                "Type": "python-pkg",
                "Packages": [{"Name": "typing_extensions", "Version": "1"}],
            },
        ],
    }


def check(data):
    return assess(data, {"typing-extensions": "1"}, "sha256:test")


def test_complete_scan_preserves_all_severity_counts_and_inputs():
    data = report()
    data["Results"][0]["Vulnerabilities"] = [
        {"VulnerabilityID": "invented-" + s, "Severity": s}
        for s in ("MEDIUM", "LOW", "UNKNOWN")
    ]
    original = deepcopy(data)
    result = check(data)
    assert result["gate"] == "PASS"
    assert result["counts"] == {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 1,
        "LOW": 1,
        "UNKNOWN": 1,
    }
    assert data == original


@pytest.mark.parametrize("severity", ["HIGH", "CRITICAL"])
def test_any_blocking_finding_fails_without_waiver(severity):
    data = report()
    data["Results"][0]["Vulnerabilities"] = [
        {"VulnerabilityID": "invented-high", "Severity": severity}
    ]
    assert check(data)["gate"] == "FAIL"
    assert check(data)["blocking_ids"] == ["invented-high"]


@pytest.mark.parametrize(
    "fault",
    [
        "identity",
        "os",
        "eol",
        "os_inventory",
        "python_inventory",
        "version",
        "severity",
    ],
)
def test_incomplete_or_wrong_evidence_is_rejected(fault):
    data = report()
    if fault == "identity":
        data["Metadata"]["ImageID"] = "sha256:other"
    elif fault == "os":
        data["Metadata"]["OS"] = {}
    elif fault == "eol":
        data["Metadata"]["OS"]["EOSL"] = True
    elif fault == "os_inventory":
        data["Results"][0]["Packages"] = []
    elif fault == "python_inventory":
        data["Results"].pop()
    elif fault == "version":
        data["Results"][1]["Packages"][0]["Version"] = "2"
    else:
        data["Results"][0]["Vulnerabilities"] = [{"Severity": "invented"}]
    with pytest.raises(ValueError):
        check(data)


def test_lock_reading_uses_exact_versions_and_normalizes_names(tmp_path):
    path = tmp_path / "requirements.txt"
    path.write_text("# pinned input\ntyping_extensions==1\n    # via x\n")
    assert locked_versions(path) == {"typing-extensions": "1"}


def test_hash_continuations_do_not_hide_missing_runtime_inventory(tmp_path):
    path = tmp_path / "requirements.txt"
    digest = "--hash=sha256:" + "a" * 64
    path.write_text(f"typing_extensions==1 {digest}\nmissing==2 \\\n    {digest}\n")
    with pytest.raises(ValueError, match="every locked runtime"):
        assess(report(), locked_versions(path), "sha256:test")


@pytest.mark.parametrize(
    "bad", ["unknown>=1", "duplicate==1\nduplicate==2", "bad==2 --hash=sha256:abc"]
)
def test_lock_reader_never_silently_drops_unrecognized_pins(tmp_path, bad):
    path = tmp_path / "requirements.txt"
    path.write_text("valid==1\n" + bad)
    with pytest.raises(ValueError, match="lock entry"):
        locked_versions(path)
