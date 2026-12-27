# Verification report · Windows Drive

Base `0965fd6` on `codex/drive-task-approval`. The patch touches 14 files. The WSL checkout was a fresh Git clone of this branch with the uncommitted diff applied, using LF line endings. Windows checks ran in the original checkout.

## Merge gate

**Linux `make ci` passed, exit 0.** The Linux Rust logs contain 469 test passes including the three release backtracking tests. The complete native Windows test run remains red.

| Check | Observed outcome |
| --- | --- |
| Linux lint and formatting | Ruff passed. All 491 files already formatted. Cargo fmt passed. |
| Windows lint and formatting | Ruff lint passed. The raw format check flagged 469 files under Windows line endings. No whole-tree formatting was applied. |
| mypy, report only | 161 errors on Linux and 146 on Windows. The Makefile treats these counts as informational. |
| Protocol | 10 passed on each platform. |
| Linux Python | 9,176 passed, 74 skipped. 90.73% line coverage. |
| Windows Python under coverage | 9,087 passed, 142 skipped, 8 failed. 90.76% coverage. Seven shell-related failures passed on a Git Bash retry. The remaining timing test passed in isolation on both main and the patch. |
| Windows CI-style Python rerun | 9,104 passed, 142 skipped, 2 failed. Both failures were timing assertions. |
| Windows desktop | Debug build passed. 33 desktop tests passed with an isolated basetemp after Windows denied access to pytest's shared temp folder. |
| Windows Rust | Pinned Rust 1.98.1. Native and explicit MSVC target workspace Clippy passed with warnings as errors. 461 regular tests passed, two timing cases ignored in debug. All three release backtracking cases passed. |
| Swift | Bare State lint passed. Build and tests were skipped on Linux, as specified in the Makefile. No macOS run or recording. |
| Security | Gitleaks scanned all 88 commits reachable from this branch and found no leaks. Checksum-pinned tools, pins, audit-ignore verification, pip-audit, cargo-deny advisories, bans, licenses and sources passed. The repository's existing Pillow advisory exception applied. The Windows brain lock was also checked. |
| Workflows | Tool selection, actionlint, zizmor, workflow policy, leak and conflict-marker checks passed. Zizmor reported one ignored and one suppressed finding. |
| Focus and permission regression | Four cases failed on the preview merge and passed on the patch. Main stopped at collection because it lacks the desktop module. |
| Temporary file probe | Six assertions passed. This exercises application notes in a temporary folder. It does not demonstrate live file manipulation. |
| Live Windows desktop | The previous successful run and grouped run both yielded exactly hi. Follow-up prompts fell from three to one in these two runs. The saved ChatGPT alias was used. The other provider checks were text-only. |

## Timing failures

The last Windows suite failed `tests/test_gate_backtracking.py::test_every_deny_pattern_stays_linear_on_adversarial_repeats` and `tests/test_share_personal_data_asks.py::test_long_inputs_stay_fast`. Their test files and the underlying gate and local decider files match a85dec9. This does not establish the cause of the failures.

[Isolated retry](logs/timing-final.log) · 1 failed, 1 passed in 361.22s. The personal-data timing test passed. The backtracking test again exceeded the 10 ms cap. No threshold was changed and no failures were suppressed.

## Boundaries

The GitHub-only real desktop fixture job, Linux AppImage CI and macOS build were outside the local Linux Makefile run. The patch touches input and safety code. Issue #3045 requested a retest and did not have a go label when checked. The earlier false Finished report remains a separate issue. The draft and evidence are local.

See [commands](reproduce.md), [Windows test log](logs/win-ci.log), [Linux gate log](logs/make-ci.log), [security checks](logs/linux-security.log), [native tests](logs/rust.log) and [release timing](logs/release.log). Logs use placeholders for local machine paths. Large diagnostic logs for the initial coverage run, Windows format check and mypy are supplied as summaries.
