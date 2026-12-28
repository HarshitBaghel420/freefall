# Windows image paths on PR #3458

Tested commit `ceca15cbf2db4a60eb9baf960fb14e8d05537b79` after merging upstream `9c899c0`. Only keys.rs and win/input.rs changed in the fix.

The new tests exercise alternate drive letters for both Notepad layouts and the Start search predicate. The helper requires an ASCII drive letter and a rooted path. It rejects nested paths, UNC shares, malformed drives, empty or parent package components and a mismatched Notepad publisher suffix. The test covers path recognition, not executable signing or proof of installation on a particular drive.

## Before and after

[Four tests failed](red.log) with the original conditions extracted for testing. [All four passed](green.log) after the fix. The merged run also passed all 144 tests in the Windows library. No live non-C Windows installation was available.

## Contribution checks

- [Linux make ci](ci.log) reached the security gate. Ruff and formatting passed, 194 mypy errors were report-only, 10 protocol tests passed, 12,818 Python tests passed with 86 skips and 91.31% coverage. Rust passed 539 tests including the full release timing set. Swift lint passed, with macOS build and tests skipped.
- Gitleaks found no leaks across 105 commits. Python audits passed with the existing exception. Cargo-deny flagged RUSTSEC-2026-0724 for zbus 5.13.2. The Linux manifest and lockfile match upstream. No ignore was added. [Remaining workflow, leak and conflict checks](other.log) passed separately.
- Windows native formatting, Clippy and build passed. [Parallel Rust run](rust.log) hit two safety timing limits. [Serial Rust rerun](serial-rust.log) passed 534 tests. Windows Python [timed out](win-python.log) in the backtracking sweep at 15 minutes. [All other tests](win-resume.log) yielded 12,705 passes, 175 skips, four failures and 17 setup errors. One failure and all setup errors involved missing symlink privileges. The MSI test selected the checkout's Freefall.cmd. It [passed from a neutral working directory](retry.log), where the simulated Safari timeout and long-input timing failure persisted. Output excerpts omit personal paths and long command details.

## Reproduce

Use the CONTRIBUTING.md toolchain. Linux ran in WSL with the existing 600-second per-test watchdog override. All timing assertions remained unchanged.

~~~sh
FREEFALL_TEST_TIMEOUT_S=600 make ci
make -k ci-workflows ci-leaks ci-conflicts
~~~

On Windows, run with Python 3.12, Git Bash on PATH, the desktop dependencies installed and a fresh private temporary test root outside untrusted node_modules ancestors.

~~~powershell
$env:FREEFALL_TEST_TIMEOUT_S='600'
$env:PYTHONPATH="$PWD;$PWD\src"
$env:FREEFALL_PYTHON=(Get-Command python).Source
cargo +1.98.1 test --locked --manifest-path clients/Cargo.toml -p freefall-windows --lib verified_typing_
cargo +1.98.1 fmt --manifest-path clients/Cargo.toml --all --check
cargo +1.98.1 clippy --locked --manifest-path clients/Cargo.toml --workspace --all-targets -- -D warnings
cargo +1.98.1 build --locked --manifest-path clients/Cargo.toml -p freefall-windows --bin freefall-windows
cargo +1.98.1 test --locked --manifest-path clients/Cargo.toml --workspace
$env:RUST_TEST_THREADS='1'
cargo +1.98.1 test --locked --manifest-path clients/Cargo.toml --workspace --no-fail-fast
python -m pytest -p no:cacheprovider -o addopts= -q --tb=short
python -m pytest -p no:cacheprovider -o addopts= -q --tb=short --deselect=tests/test_gate_backtracking.py::test_every_deny_pattern_stays_linear_on_adversarial_repeats
~~~

## Contributor prompt for this follow-up

> ok fix both issues, add regression tests and run all the checks as per CONTRIBUTING.md then update the existing pr

The earlier contributor transcript remains partial.
