"""Regenerate/check the documented OpenAPI contract without running simulations."""

import argparse
import json
import sys
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "backend"))
    from app.main import create_app

    content = json.dumps(create_app().openapi(), indent=2, sort_keys=True) + "\n"
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = root / "docs" / "openapi.json"
    if args.check:
        if not path.exists() or path.read_text() != content:
            raise SystemExit("OpenAPI snapshot is stale; run make api-contract")
        print("PASS: documented OpenAPI matches current application schemas")
    else:
        path.write_text(content)
        print("Wrote docs/openapi.json")


if __name__ == "__main__":
    main()
