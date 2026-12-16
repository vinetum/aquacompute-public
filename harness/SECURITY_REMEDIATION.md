# Focused Stage 07 image-security remediation

Observed 2026-12-16 (America/Chicago). Continue `stage07-verification`, draft
[PR #8](https://github.com/vinetum/aquacompute/pull/8), base `main`.
Starting commit: `a7938c1e06e4a1457fb415a385767fa689bb5d14`. Fresh selected
workspace had no checkout or edits; cloned the existing branch and independently
verified PR head/base/draft state. No new feature branch, merge or deployment.

**Stage 07 acceptance: FAIL pending complete re-verification.** Local image-security
gate now passes; final performance/reliability and hosted CI evidence are pending.
Previous Stage 07 fixes, 322 existing backend cases, 61 frontend cases, 24 browser
cases and every historical QA evidence file are preserved. Stage 08 is not invoked.
This executes only the security recovery in `prompts/12_FIX_AND_REVERIFY.md`.

## Observed failure and root cause

The initial final runtime had 53 HIGH package/advisory entries representing 13
unique IDs, in 21 Debian binary package names. All originate in the inherited
Debian 13 base OS. None originates in the application Python lock, npm lock,
frontend assets or Node builder. Some are duplicate source-package matches across
libraries and utilities, rather than 53 independently demonstrated exploits.

A clean original build failed with APT exit 100: pinned passwd/login.defs
`1:4.17.4-2+deb13u1` disappeared from the live repositories. Today's candidate is
`1:4.17.5-0+deb13u1`. Therefore the original final image cannot be recreated
byte-for-byte from live APT, and no preserved image archive is available locally.
The historical full runtime scan remains intact in `QA_IMAGE_AUDIT.json`.

Reproduced the inherited problem by scanning the exact original immutable base
with today's database: **60 HIGH, 93 MEDIUM, 90 LOW, 21 UNKNOWN, 0 CRITICAL**.
This is explicitly a **base-only** rescan, not a fictional current scan of the
unavailable original application image. New database findings and the previously
applied package/pip changes explain why its counts differ from the historical
runtime. Both complete reports are preserved.

Current Debian vendor records and actual APT policy show OpenSSL fixes now
available (`3.5.10-1~deb13u1`), but no trixie fixes for the other eleven original
IDs. SQLite/ncurses/ACL/systemd/util-linux/Perl fixes exist upstream or in newer
Debian suites; mixing unstable packages or force-removing essential packages is
not a maintained stable-runtime solution. No source-family finding was waived
on the assumption that an endpoint does not currently exercise it.

## All thirteen original HIGH advisories

At the original scan, every affected component below was present in the final
runtime and every recorded `FixedVersion` was null. Current fix information is
separate from that dated snapshot. Full per-package original versions, final
inventory, dispositions and relevant vendor records are preserved in
[original-high-dispositions.json](security/2026-12-16/original-high-dispositions.json)
and [vendor-evidence.json](security/2026-12-16/vendor-evidence.json).

| Advisory | Original affected packages / versions | Current fix information | Final runtime / status |
| --- | --- | --- | --- |
| CVE-2026-76642 | bsdutils `1:2.41.5-0+deb13u1`; libblkid1 `2.41.5-0+deb13u1`; liblastlog2-2 `2.41.5-0+deb13u1`; libmount1 `2.41.5-0+deb13u1`; libsmartcols1 `2.41.5-0+deb13u1`; libuuid1 `2.41.5-0+deb13u1`; login `1:4.16.0-2+really2.41.5-0+deb13u1`; mount `2.41.5-0+deb13u1`; util-linux `2.41.5-0+deb13u1` | 2.42.3 (upstream); no fixed trixie version | libuuid `2.42.4-r4`; **PATCHED** |
| CVE-2026-78408 | bsdutils `1:2.41.5-0+deb13u1`; libblkid1 `2.41.5-0+deb13u1`; liblastlog2-2 `2.41.5-0+deb13u1`; libmount1 `2.41.5-0+deb13u1`; libsmartcols1 `2.41.5-0+deb13u1`; libuuid1 `2.41.5-0+deb13u1`; login `1:4.16.0-2+really2.41.5-0+deb13u1`; mount `2.41.5-0+deb13u1`; util-linux `2.41.5-0+deb13u1` | 2.42.4 (upstream); no fixed trixie version | libuuid `2.42.4-r4`; **PATCHED** |
| CVE-2026-78409 | bsdutils `1:2.41.5-0+deb13u1`; libblkid1 `2.41.5-0+deb13u1`; liblastlog2-2 `2.41.5-0+deb13u1`; libmount1 `2.41.5-0+deb13u1`; libsmartcols1 `2.41.5-0+deb13u1`; libuuid1 `2.41.5-0+deb13u1`; login `1:4.16.0-2+really2.41.5-0+deb13u1`; mount `2.41.5-0+deb13u1`; util-linux `2.41.5-0+deb13u1` | 2.42.3 (upstream); no fixed trixie version | libuuid `2.42.4-r4`; **PATCHED** |
| CVE-2026-78410 | bsdutils `1:2.41.5-0+deb13u1`; libblkid1 `2.41.5-0+deb13u1`; liblastlog2-2 `2.41.5-0+deb13u1`; libmount1 `2.41.5-0+deb13u1`; libsmartcols1 `2.41.5-0+deb13u1`; libuuid1 `2.41.5-0+deb13u1`; login `1:4.16.0-2+really2.41.5-0+deb13u1`; mount `2.41.5-0+deb13u1`; util-linux `2.41.5-0+deb13u1` | 2.42.3 (upstream); no fixed trixie version | libuuid `2.42.4-r4`; **PATCHED** |
| CVE-2026-54369 | libacl1 `2.3.2-2+b1` | 2.4.0 (upstream); no fixed trixie version | Affected package family absent; **REMOVED** |
| CVE-2025-69720 | libncursesw6 `6.5+20250216-2`; libtinfo6 `6.5+20250216-2`; ncurses-base `6.5+20250216-2`; ncurses-bin `6.5+20250216-2` | 6.5-20251213 or later (upstream); no fixed trixie version | ncurses `6.6.20261212-r0`; ncurses-terminfo-base `6.6.20261212-r0`; **PATCHED** |
| CVE-2026-119373 | libsqlite3-0 `3.46.1-7+deb13u2` | 3.54.1 (Debian source fixed version); no fixed trixie version | sqlite-libs `3.55.0-r0`; **PATCHED** |
| CVE-2026-119374 | libsqlite3-0 `3.46.1-7+deb13u2` | 3.54.1 (Debian source fixed version); no fixed trixie version | sqlite-libs `3.55.0-r0`; **PATCHED** |
| CVE-2026-119379 | libsqlite3-0 `3.46.1-7+deb13u2` | 3.54.1 (Debian source fixed version); no fixed trixie version | sqlite-libs `3.55.0-r0`; **PATCHED** |
| CVE-2026-107494 | libssl3t64 `3.5.9-1~deb13u1`; openssl `3.5.9-1~deb13u1`; openssl-provider-legacy `3.5.9-1~deb13u1` | trixie 3.5.10-1~deb13u1 available; Wolfi openssl-4.0 4.0.4-r0 | openssl-4.0-libcrypto `4.0.4-r5`; openssl-4.0-libssl `4.0.4-r5`; **PATCHED** |
| CVE-2026-124709 | libssl3t64 `3.5.9-1~deb13u1`; openssl `3.5.9-1~deb13u1`; openssl-provider-legacy `3.5.9-1~deb13u1` | trixie 3.5.10-1~deb13u1 available; Wolfi openssl-4.0 4.0.4-r0 | openssl-4.0-libcrypto `4.0.4-r5`; openssl-4.0-libssl `4.0.4-r5`; **PATCHED** |
| CVE-2026-16742 | libsystemd0 `257.13-1~deb13u1`; libudev1 `257.13-1~deb13u1` | 261.2 (upstream); no fixed trixie version | Affected package family absent; **REMOVED** |
| CVE-2026-9538 | perl-base `5.40.1-6+deb13u1` | 5.42.3 / Archive::Tar 3.10 (upstream); no fixed trixie version | Affected package family absent; **REMOVED** |

Sources: [Debian tracker JSON](https://security-tracker.debian.org/tracker/data/json),
[Wolfi security feed](https://packages.wolfi.dev/os/security.json),
[SQLite changes](https://sqlite.org/changes.html),
[ncurses NEWS](https://invisible-island.net/ncurses/NEWS.html).
SQLite 3.55.0 exceeds the vendor fixed source version 3.54.1; ncurses
6.6.20261212 follows the upstream 6.5-20251213 fix. Wolfi records both OpenSSL
IDs fixed in openssl-4.0 4.0.4-r0; installed is 4.0.4-r5. util-linux 2.42.4
includes the four cited upstream fixes; only its libuuid library remains.
ACL/Perl/systemd families and their checked library paths are absent. These are
patch/removal observations, not a claim that the old image was unexploitable.

## Alternatives and chosen change

All candidate scans used Trivy **0.77.0**, a verified official archive, and the
same newly downloaded database snapshot. Counts are package/advisory entries;
these are base images before installing application dependencies.

| Candidate | HIGH | CRITICAL | Result |
| --- | ---: | ---: | --- |
| Current official Python 3.12 slim-trixie | 60 | 0 | Tag still resolves to the old digest; stable patches alone leave original blockers |
| Python 3.12 slim-bookworm | 89 | 2 | More unresolved advisories; not adopted |
| Python 3.12 Alpine 3.23 | 23 | 0 | Older maintained distro, stale Python base; not adopted |
| Python 3.12.16 Alpine 3.25 | 0 | 0 | Five MEDIUM/one LOW pip entries; more importantly, rejected by exact scientific replay |
| Ubuntu Python 3.12 /24.04 | 7 | 0 | Findings in its Go/Pebble components; default UID also failed this rootless environment; not adopted |
| Chainguard/Wolfi Python, selected digest | 0 | 0 | glibc; patched libraries, no admin utilities; all scientific fingerprints and backend tests pass |

Alpine's workload identity matched but the first 50-job internal report differed
in 54 numeric leaves at floating-point roundoff scale (musl/libm versus glibc).
Existing exact replay checks were retained, not loosened to permit migration.

The chosen publicly pullable vendor image provides **Python
3.15.3_git20261211**, glibc 2.44, OpenSSL 4.0.4, SQLite 3.55.0 and ncurses
6.6.20261212. This is the observed vendor build (its Python version reports a
patched/dirty 3.15 branch), not a claim of an unmodified CPython release.
Repository requirement is Python 3.12+; development 3.12 remains tested, and CI
now runs the complete backend suite on the exact production interpreter too.

- Runtime and dependency builder both pin
  `cgr.dev/chainguard/python@sha256:e236d0b4397bb55a0daa127df8734bba2a13c38305a71d1ffce4a3d0ba31b5fe`.
- Build-only uv 0.13.16 pins
  `ghcr.io/astral-sh/uv@sha256:492bbd8e3e2c99944a4c1d7b27710e89394d969552b744997797029223094c09`.
  It installs **only binary wheels, no additional resolution**, from the unchanged
  complete Python locks. uv, compilers and the installer script are absent from
  the final image. Optional proxy CA is a transient BuildKit secret.
- Node 22 Alpine build base now pins
  `sha256:83d923b3c7447fd998cbada9d918d67f64efc7375a104f4ce681f0e8cd496400`.
  npm versions and integrity lock are unchanged; only compiled assets enter runtime.
- No pip CLI/module, shell, account manager, Node, compiler or uv in runtime.
  The vendor still supplies its updated ensurepip bootstrap wheel (OS package
  py3-pip-wheel 26.3.1); it is included in scan coverage, not concealed or stripped.
- UID/GID 10001, root-owned source, read-only smoke, one Uvicorn worker, injected
  PORT/default 10000 and LOG_LEVEL remain. A shell-free Python exec preserves PID 1
  signal delivery. No service, database, persistence or external API was added.

## Verified compatibility fixes

Running all original backend tests on the new interpreter initially found
**3 failures /319 passes**. Corrected both causes without changing those tests:

1. Python 3.14+ `Path.is_file()` hides filesystem errors and non-strict resolve
   handles loops differently. Overlong paths and symlink loops incorrectly fell
   through to HTTP 200 SPA HTML. Explicit stat catches only missing paths for
   fallback; malformed filesystem paths continue to return JSON 404.
2. Standard-library HTTP reason descriptions changed 413/422 OpenAPI text.
   Explicit existing API v1 descriptions keep the entire generated schema and
   TypeScript declarations byte-identical. No status, response shape or scientific
   quantity changed.

Scientific engine/formulas/fixtures/generator/policies, input versions, tie rules,
parity safeguards and frontend source are byte-identical to starting commit.
All twelve scenario fingerprints matched Stage 06 during a 48-response candidate
replay probe. That preliminary probe overlapped a build and is **not used for
performance claims**; final quiet and constrained measurements follow separately.

## Final image and complete scan evidence

Final local image:
`sha256:9afbe4f2c11cc6f2a306a2c8819b326b340847d2ca21c1c921af145a5bc4aae1`;
**82,639,229 bytes**, linux/amd64. This is a local image config ID, not a published
registry manifest or Render deployment digest.

| Severity | Original Stage 07 runtime (Nov 29) | Final runtime (Dec 16) |
| --- | ---: | ---: |
| CRITICAL | 0 | 0 |
| HIGH | 53 (13 unique) | 0 |
| MEDIUM | 79 | 0 |
| LOW | 81 | 0 |
| UNKNOWN | 13 | 0 |
| Total | 226 | 0 |

Current Trivy DB version 2: **UpdatedAt 2026-12-16T13:30:35.417983816Z**,
downloaded **2026-12-16T19:56:54.503374428Z**. DB SHA-256
`fb71ec23fa041019850f1ae298abf74e4714e031b0e985082878dae2ca60ce26`.
Trivy archive SHA-256
`c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6`.
No scanner downgrade, severity filter, ignore list, ignore-unfixed option or VEX
waiver. Final scan includes **35 OS packages and all 14 exact locked Python
runtime distributions**. Gate verifies actual image identity and package coverage
before checking every finding; no new HIGH/CRITICAL findings are present.

Complete raw scans, including all candidate results, are compressed losslessly in
[security/2026-12-16](security/2026-12-16/MANIFEST.json). MANIFEST records their
compressed/uncompressed hashes. [scanner-final.json](security/2026-12-16/scanner-final.json),
[scan-gate.json](security/2026-12-16/scan-gate.json) and
[runtime-inventory.json](security/2026-12-16/runtime-inventory.json) retain tool/DB,
coverage and installed-component evidence. Historical QA_* files are unchanged.

## Commands and actual results

Run from repository root. Local logs are under `/workspace/security-remediation`.
The optional build CA is used only in this managed proxy environment.

| Command | Actual result |
| --- | --- |
| `make setup` | PASS, unchanged Python/npm pins |
| `make test` | **333 passed**, 1 inherited warning, 16.82 s (322 preserved +11 scan-gate regressions) |
| `make lint-backend` / `.venv/bin/python -m pip check` | PASS |
| `npm --prefix frontend test` | **61 passed /5 files**, 27.24 s |
| `npm --prefix frontend run lint` / `run typecheck` / `run build` | PASS; 118 modules, JS 429.54 kB (125.63 gzip), CSS 25.81 kB (6.75 gzip) |
| `.venv/bin/python scripts/export_openapi.py --check` | PASS |
| `make api-contract` + `git diff --exit-code -- docs/openapi.json frontend/src/api/schema.d.ts` | PASS, no contract drift |
| `docker build --target backend-tests --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt .` | **333 passed**, 1 inherited warning, 13.28 s, production Python/libraries |
| `docker build --no-cache --pull --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -t aquacompute:stage07-security .` | PASS, final image above |
| `/workspace/tools/trivy image --cache-dir /workspace/security-remediation/trivy-cache --scanners vuln --list-all-pkgs --format json --output /workspace/security-remediation/scan-final.json aquacompute:stage07-security` | PASS, current DB, all severities zero |
| `.venv/bin/python scripts/verify_image_scan.py /workspace/security-remediation/scan-final.json --image-id sha256:9afbe4f2c11cc6f2a306a2c8819b326b340847d2ca21c1c921af145a5bc4aae1` | PASS, 35 OS/14 pinned Python distributions, zero blocked IDs |
| `.venv/bin/python scripts/smoke_container.py --image aquacompute:stage07-security --name aquacompute-security-qa --port 10001 --request-limits --keep-running --output /workspace/security-remediation/container-final.json` | Functional PASS; local quota enforcement NOT_VERIFIED |
| `AQUACOMPUTE_TEST_URL=http://127.0.0.1:10001 PLAYWRIGHT_CHROMIUM_EXECUTABLE=/usr/bin/chromium npm --prefix frontend run test:browser` | **6 passed /41.0 s**, actual final image |
| Same environment, `npm --prefix frontend run test:integration` | **18 passed /1.5 min**, actual final image plus isolated real-engine adversarial API |
| `uvx pip-audit --strict --disable-pip --no-deps -r backend/requirements-dev.txt -f json` | 23 packages, no known advisories; version 2.10.1 |
| `npm --prefix frontend audit --json` | No known advisories |
| `/workspace/tools/actionlint -shellcheck='' .github/workflows/ci.yml` | PASS, 1.7.12; archive checksum verified; separate ShellCheck not claimed |
| `git diff --check` | PASS |

Observed failures were retained: original APT pins unavailable; Alpine replay
roundoff; three production-Python test failures before compatibility fixes;
large latest-dev-image pull and one final Node build hit local VFS storage limits.
The final solution needs no development base image. Only audit-created candidate
images/build cache were cleared; source, history, locks and evidence were preserved.
The clean retry succeeded. No failed test was skipped, removed or weakened.

## Resource/reliability and hosted CI

[HOSTED_REVERIFY_PENDING] Quiet final local measurements and hosted CI are still
pending at this commit. Local rootless Docker reports CgroupDriver=none and
inherited 2-CPU/8-GiB limits, so .5 CPU/512 MiB/no-swap enforcement is NOT_VERIFIED
locally. CI requires kernel values 50000/100000, 536870912 and 0 before measuring.
Neither those limits nor the performance observations establish Render plan terms
or deployment fitness.

CI now additionally builds/runs all backend tests on the production interpreter,
rebuilds with `--no-cache --pull`, downloads checksum-pinned Trivy 0.77.0, refreshes
its database, scans all packages/severities and fails on any HIGH/CRITICAL finding
or missing OS/Python coverage. Eleven new tests verify the non-waivable gate,
malformed coverage, wrong versions/image and original-data preservation. Existing
functional/browser/contract/constraint/recovery checks remain enabled. Raw scans,
scanner metadata and measurements are artifacts even when a later step fails.

## Risks and next action

No original advisory is waived: ten are patched/replaced, three package families
are absent. Remaining gate blocker at this capture is completion of full hosted
re-verification and performance/reliability observations, not an unresolved HIGH
in the final local scan. Keep PR #8 draft until evidence is reconciled.

Known limitations: public vendor latest channel requires deliberate digest refresh
and is not a promise of LTS/security support for an immutable digest; new runtime
interpreter/library versions carry maintenance and memory/performance trade-offs;
only linux/amd64 is tested. Runtime retains vendor ensurepip bootstrap wheel.
Pins are unchanged but Python wheel artifacts are not hash-locked. Actual Render,
full manual/cross-browser accessibility, sustained load/abuse and public-source /
license release decisions remain unverified. Synthetic/model/matched-subset limits
are unchanged. Zero known scanner findings is not a vulnerability-free claim.

Exact pending action: finish the Stage 07 suite already authorized, then update
this report/status from actual hosted outcomes. Do not start Stage 08, deploy or
merge PR #8. If the final gate passes, next prompt is `prompts/08_ADVERSARIAL_REVIEW.md`
on a separate explicit user invocation.
