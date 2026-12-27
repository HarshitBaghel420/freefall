# PR #3458 after merging upstream safety changes

The tested commit is `3f1bf1d8aa6990de75ab42f899a5b9f90d4f0e6c`. Its second parent is upstream `f5e19abac1d4d8f6868625b83ff0ccc30ab6e65d`. Local paths are redacted and line endings normalized. All tests of this merge ran offline or as build, audit and CI checks. The [attended Drive recording and issue log](../checklist/README.md) are from the earlier commit fcf3850.

## Linux on WSL, Python 3.12.3 and Rust 1.98.1

**[PR-profile CI passed](serial.log)** with `FREEFALL_TEST_TIMEOUT_S=600 make ci BACKTRACKING=pr` running serially, exit 0. Python reported 12,622 passed and 86 skipped, 91.30% coverage. Ten protocol tests and 535 Rust tests passed. The local decider caught every risky case in the confirmation suite. The default invocation and first retry failed as detailed below.

- [Default make ci](ci.log) stopped after the 120-second watchdog fired in the Python safety code. The log ended with a segmentation fault. [The covered safety comparison file](probe.log) passed all seven tests with the documented 600-second per-test timeout. One took 223.33 seconds.
- [Full-profile retry](retry.log) with that timeout ran alongside independent CI stages. The Python suite reported 12,621 passed, 86 skipped and one timing failure. Two measurements exceeded 10 ms. [Coverage](coverage.log) was 91.32%. [Confirmation recall](recall.log) passed separately.
- The same timing test run by itself [passed on this PR](timing-pr.log) and [exceeded the limit on upstream](timing-main.log). The two revisions have identical safety code, timing test and fixture. No timing threshold was modified.
- [Full Rust gate](ci-rust.log) passed 535 tests including four release timing cases. [Swift lint](ci-swift.log) passed. Linux skipped the macOS build and tests. [Security](ci-security.log) passed with the existing Pillow advisory exception. Gitleaks scanned 103 commits with no leaks. The report-only mypy count was 194.

The previous revision fcf3850 lacked upstream deny rules. Its cross-tree safety comparison failed. I stopped that earlier job after reproducing the failure, merged upstream and ran the safety comparison again. No test was deleted or relaxed.

## Windows

- [Build](build.log), [Clippy](clippy.log) and [279 Rust tests](rust.log) passed. Rust formatting passed.
- [Desktop and safety tests](safety.log) passed all 1,000 cases. [The same Start regression](compare.log) that [failed against the upstream server](../checklist/compare-checklist-main.log) passed after the merge.
- The [provider test in the default temp tree](acl.log) reported 62 passed, 25 skipped and one failed. A pre-existing ancestor node_modules directory failed the CLI ownership check. A new private test root outside that tree produced [63 passed and 25 skipped](isolated.log) without changing provider code, trust checks or tests. No existing folder permissions were changed.

## Reproduction

Use the project toolchain in a clean checkout. The checkout needs an origin/main ref for the cross-tree comparison. The combined PR-profile run should have the machine to itself. The timeout variable is supported by tests/hang_guard.py and affects the test watchdog. The Python 10 ms limit stays unchanged.

~~~sh
make ci
FREEFALL_TEST_TIMEOUT_S=600 make ci
FREEFALL_TEST_TIMEOUT_S=600 make ci BACKTRACKING=pr
make ci-rust
make ci-swift
make ci-security
.venv/bin/python -m coverage report --format=total --fail-under=90
.venv/bin/python scripts/confirm_recall.py --check --out .scratch/recall/ci.json
FREEFALL_TEST_TIMEOUT_S=600 .venv/bin/python -m coverage run --data-file=.scratch/coverage/isolated -m pytest -p no:cacheprovider --basetemp .scratch/isolated-tmp -vv --durations=4 tests/test_gate_never_laxer_probe.py
~~~

Run the following separately at each revision using the same virtual environment and an unused temporary directory.

~~~sh
PYTHONPATH="$PWD/src" FREEFALL_TEST_TIMEOUT_S=600 python -m coverage run --data-file=.timing -m pytest -p no:cacheprovider --basetemp .timing-tmp -o addopts= -q --tb=short tests/test_gate_backtracking.py::test_every_deny_pattern_stays_linear_on_adversarial_repeats
~~~

For Windows use the [desktop commands](../checklist/README.md) with the merged checkout. To reproduce the provider comparison, use a newly created private test parent for each run, first beneath the normal temporary directory and then outside the user profile, without any untrusted node_modules ancestor. Set FREEFALL_TEST_ROOT to that private parent and run the following in PowerShell.

~~~powershell
$env:PYTHONPATH="$PWD;$PWD\src"
$tmp=Join-Path $env:FREEFALL_TEST_ROOT ('tests-'+[guid]::NewGuid())
python -m pytest -p no:cacheprovider --basetemp $tmp -o addopts= -q --tb=short tests/test_chatgpt_provider.py
cargo +1.98.1 fmt --manifest-path clients/Cargo.toml --all --check
cargo +1.98.1 clippy --locked --manifest-path clients/Cargo.toml --workspace --all-targets -- -D warnings
cargo +1.98.1 build --locked --manifest-path clients/Cargo.toml -p freefall-windows --bin freefall-windows
cargo +1.98.1 test --locked --manifest-path clients/Cargo.toml -p freefall-client-core -p freefall-windows --lib --test session_fake
~~~
