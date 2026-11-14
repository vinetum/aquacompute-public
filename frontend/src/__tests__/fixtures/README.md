These JSON files are **test-only** captures of the actual FastAPI application.
`scripts/generate_ui_fixtures.py` (from the repository root) constructs explicitly invented
adversarial inputs and delegates all accounting, scheduling and serialization
to the existing engine/API. Run from the repository root with:

    .venv/bin/python scripts/generate_ui_fixtures.py

No fixture is imported by the functioning dashboard. Capture durations in
`timing.elapsed_ms` are incidental observations, never benchmarks. The shared
`docs/examples/compare-response.json` is a real generated eight-region case.
