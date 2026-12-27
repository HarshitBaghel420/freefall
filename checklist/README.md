# Windows Drive checklist for PR #3458

Tested PR commit `fcf38506042f0132a480a3d90dd9f8199dca4b3c` against upstream `f5e19abac1d4d8f6868625b83ff0ccc30ab6e65d`. These runs are separate from the earlier preview tests.

## What changed for users

The same desktop client requested three additional confirmations from the upstream server when opening Start with a sensitive task in context. The PR server allowed the Start shortcuts. The test also verifies that repeated sends, delete and close still prompt, and that approval expires when the task changes.

| Test | Observation |
| --- | --- |
| [Upstream server](compare-checklist-main.log) | Failed at the assertion that Start should issue no prompts. The first extra prompt was for the Windows key. |
| [PR server](compare-submission.log) | Passed, including four sensitive prompts and task expiry. |
| [Windows safety and desktop suite](checklist-safety.log) | 1,000 passed. Includes secure fields, password-manager capture, task consent, cancellation and trash protection. |

Main has no desktop client. For the upstream run I copied the PR desktop package and the test into a disposable archive of main, leaving upstream server and safety code untouched. This isolates server behavior. Main alone cannot run the desktop test.

## Live issue log

The selected planner was `chatgpt:`. Its underlying model version was unavailable. The [harness](../harness.py) constrained the allowed commands, checked the foreground window and left native confirmations to a person.

1. [Stale Return](live-1.jsonl) — approval took 34.8 seconds. The client reported `no_frame_mapping`, stopped and did not post Return.
2. [Restored content](live-2.jsonl) — Notepad already contained exactly `hi` when first observed. The planner reported completion without a typing command. The harness rejected the result. A completion message alone remains insufficient evidence.
3. [New blank editor](live-3.jsonl) — one follow-up approval for Return. The harness verified a blank Notepad target, an acknowledged `type "hi"` command and exact readback. The [46-second recording](drive.mp4) shows the Freefall panel only. The Win32 observations are in the JSONL.

## How to reproduce

Use Python 3.12 with the desktop and test dependencies on Windows, plus Rust 1.98.1. Start in a clean checkout of the PR commit. Use a fresh working directory for the comparison. The commands below assume the two Git revisions are available locally.

~~~powershell
$pr = $PWD.Path
$py = (Get-Command python).Source
$base = Join-Path $env:TEMP ('ff-base-'+[guid]::NewGuid())
New-Item -ItemType Directory $base
git archive --format=tar -o "$base/main.tar" f5e19ab src tests pyproject.toml clients/windows
tar -xf "$base/main.tar" -C $base
Copy-Item clients/windows/desktop "$base/clients/windows/" -Recurse
Copy-Item tests/test_desktop_runtime.py "$base/tests/"
foreach ($dir in $base,$pr) {
    Push-Location $dir
    $env:PYTHONPATH="$PWD;$PWD\src"
    $tmp=Join-Path $env:TEMP ('ff-compare-'+[guid]::NewGuid())
    & $py -m pytest -p no:cacheprovider --basetemp $tmp -o addopts= -q --tb=short tests/test_desktop_runtime.py::test_drive_task_approval_covers_start_but_sensitive_actions_ask_every_time
    Pop-Location
}
$tmp=Join-Path $env:TEMP ('ff-safe-'+[guid]::NewGuid())
& $py -m pytest -p no:cacheprovider --basetemp $tmp -o addopts= -q --tb=short tests/test_desktop_runtime.py tests/test_desktop_ui.py tests/test_desktop_settings.py tests/test_windows_desktop.py tests/test_secure_field_retry.py tests/test_capture_password_managers.py tests/test_safety_tasks_capture.py tests/test_gate_offline_trash.py
cargo +1.98.1 build --locked --manifest-path clients/Cargo.toml -p freefall-windows --bin freefall-windows
~~~

For the live run, place the built executable under `clients/target/debug` and copy the evidence harness to `.scratch/harness.py`. On a disposable desktop without private content, sign in to the ChatGPT planner, ensure Notepad opens a new blank window and run `python .scratch/harness.py fresh-run`. This shares the first display and controls real input. Check the targets before accepting prompts. Press Esc twice to stop.

For an offline check from this evidence folder, run `python ../verify.py live-3.jsonl`. The verifier also rejects five incomplete variants. The first two logs must fail verification. Paths in test output have been redacted.
