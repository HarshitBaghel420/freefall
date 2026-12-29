# Windows and dependency follow-up for PR #3458

Tested [4e3c71c](https://github.com/HarshitBaghel420/freefall/commit/4e3c71c53433107d7cd5d1f9615dfd8134905ea6) offline. Linked logs contain selected result lines with machine-specific paths omitted. The [earlier report](../paths/README.md) records the previous failures.

## Linux under WSL

- [Full CI](final-ci.log) passed with `FREEFALL_TEST_TIMEOUT_S=600 make ci`. The override extends the general test watchdog. The safety timing assertions stayed in place. Python had 12,835 passes, 86 skips and 91.30% coverage. Ten protocol tests passed. The nonblocking mypy report lists 194 errors.
- [Dependency checks](deps.log) passed with `make ci-deps`. The Linux client pins zbus 5.19.1 for RUSTSEC-2026-0724 and requires Rust 1.87. No advisory exemption was added.

## Native Windows

- The [focused rerun](fixed.log) passed 109 tests during development. The checkout launcher is now `FreefallDesktop.cmd` so it cannot intercept calls to an installed freefall executable. Directory tests use real junctions when the OS denies symlink creation. The simulated Safari timeout has a shorter test wait.
- [Full Python](group-win.log) had 12,734 passes, 175 skips and 10 failures. All ten prefix groups exceeded the 10 ms limit on at least one input. Each group now runs under its own watchdog. There were no setup errors. The command was `python -m pytest -p no:cacheprovider --basetemp <private-temp-dir> -o addopts= -q --tb=short --durations=10` with Python 3.12, Git Bash utilities on PATH and FREEFALL_TEST_TIMEOUT_S=600.
- Rust 1.98.1 ran against clients/Cargo.toml. Formatting, [Clippy](final-clippy.log) and the [debug build](final-build.log) passed. Tests used RUST_TEST_THREADS=1.
- [Debug workspace](final-rust.log) is a partial extract with 207 passes and two gate timing failures recorded before the parity sweep completed.
- [Release gate library](release.log) passed all 47 tests, including both debug timing failures.

```sh
cargo +1.98.1 fmt --manifest-path clients/Cargo.toml --all --check
cargo +1.98.1 clippy --locked --manifest-path clients/Cargo.toml --workspace --all-targets -- -D warnings
cargo +1.98.1 build --locked --manifest-path clients/Cargo.toml -p freefall-windows --bin freefall-windows
cargo +1.98.1 test --locked --manifest-path clients/Cargo.toml --workspace --no-fail-fast
cargo +1.98.1 test --locked --manifest-path clients/Cargo.toml -p freefall-gate --lib --release
```

No new attended Drive or macOS run. Earlier live evidence applies to fcf3850 only.

## Upstream merge at 5b9a31d

After merging Freefall 0.4.0, locked Cargo metadata, workspace check, formatting and Python dependency audits passed with the existing exception. [Focused tests](merged-fast.log) used pytest with a private temporary directory against test_gate_never_laxer_probe, test_safety_tasks_capture, test_desktop_runtime, test_desktop_ui and test_windows_desktop. The selection was `-k "cut_modes or notepad or start_search or blank_line or windows_deny or model_changed"`. Full CI above predates this merge.
