# Reproduction notes

The review patch contains the 14 working-tree changes on top of 0965fd692a0d6ed1c80723a083a5888482d2f7ab, a local merge of the Windows preview and a85dec96ac00fbbd59b36a1f308a3b57c9a1c16a. It has not been pushed. The tests use the installed Windows Python 3.12 development environment with PySide6, and the Linux checks use a separate Linux clone with the same patch. The pinned Rust toolchain is 1.98.1.

## Offline comparison

From the patched checkout in PowerShell, recreate isolated baseline copies with the two new test files. The main baseline has no desktop package. Do not count its import error as a behavioral regression.

```powershell
$d='.scratch/final-pr'
$py=(Resolve-Path .tools/test-312/Scripts/python.exe).Path
foreach ($rev in 'a85dec9','0965fd6'){
$dest="$d/base-$rev"
New-Item -ItemType Directory -Force $dest | Out-Null
git archive --format=tar "--output=$d/$rev.tar" $rev src tests clients/windows pyproject.toml
if($LASTEXITCODE){exit 1}
tar -xf "$d/$rev.tar" -C $dest
if($LASTEXITCODE){exit 1}
Copy-Item tests/test_desktop_runtime.py "$dest/tests/"
Copy-Item tests/test_desktop_ui.py "$dest/tests/"
Push-Location $dest
$env:PYTHONPATH=(Resolve-Path src).Path
& $py -m pytest -p no:cacheprovider -o addopts= -q --tb=short tests/test_desktop_runtime.py tests/test_desktop_ui.py -k 'task_approval_covers or explicit_approval' *> "../$rev.log"
$rc=$LASTEXITCODE
Pop-Location
$rc | Set-Content "$d/$rev.rc"
Get-Content "$d/$rev.log" -Tail 7
}
$env:PYTHONPATH=(Resolve-Path src).Path
& $py -m pytest -p no:cacheprovider -o addopts= -q --tb=short tests/test_desktop_runtime.py tests/test_desktop_ui.py -k 'task_approval_covers or explicit_approval' *> "$d/after.log"
$rc=$LASTEXITCODE
Get-Content "$d/after.log" -Tail 6
exit $rc
```

## Windows checks

From PowerShell in the repository root. The first coverage run used the default Windows PATH. Set Git Bash first for the installer and shell tests in the second run. These invocations use a fresh test directory. Preserve the earlier logs before running again.

```powershell
$env:PYTHONPATH=(Resolve-Path src).Path
$d='.scratch/final-pr'
New-Item -ItemType Directory -Force $d | Out-Null
$env:COVERAGE_FILE=(Join-Path (Resolve-Path $d) '.coverage')
$py='.tools/test-312/Scripts/python.exe'
& $py -m pytest -p no:cacheprovider --basetemp "$d/schema-tmp" tests/test_protocol_spec.py *> "$d/schema.log"
$LASTEXITCODE | Set-Content "$d/schema.rc"
& $py -m coverage run -m pytest -p no:cacheprovider --basetemp "$d/python-tmp" *> "$d/python.log"
$rc=$LASTEXITCODE
$rc | Set-Content "$d/python.rc"
& $py -m coverage report --format=total --fail-under=0
Get-Content "$d/python.log" -Tail 10
exit $rc
```

```powershell
$env:Path="C:\Program Files\Git\usr\bin;"+$env:Path
$env:PYTHONPATH=(Resolve-Path src).Path
$d='.scratch/final-pr'
$env:COVERAGE_FILE=(Join-Path (Resolve-Path $d) '.rerun-coverage')
$tests=Get-Content "$d/python.log" | Where-Object { $_ -match '^FAILED ' } | ForEach-Object { ($_ -split ' ')[1] }
.tools/test-312/Scripts/python.exe -m coverage run -m pytest -p no:cacheprovider --basetemp "$d/retry-tmp" --tb=short @tests *> "$d/retry.log"
$rc=$LASTEXITCODE
Get-Content "$d/retry.log" -Tail 13
exit $rc
```

```powershell
$d=(Resolve-Path .scratch/final-pr).Path
$py=(Resolve-Path .tools/test-312/Scripts/python.exe).Path
foreach($base in 'base-a85dec9','current'){
if ($base -ne 'current'){Push-Location "$d/$base"}
$env:PYTHONPATH=(Resolve-Path src).Path
$env:COVERAGE_FILE="$d/testcov-$base"
& $py -m coverage run -m pytest -p no:cacheprovider --basetemp "$d/time-$base-tmp" tests/test_share_personal_data_asks.py::test_long_inputs_stay_fast --tb=short *> "$d/timing-$base.log"
$rc=$LASTEXITCODE
$rc | Set-Content "$d/timing-$base.rc"
Get-Content "$d/timing-$base.log" -Tail 4
if ($base -ne 'current'){Pop-Location}
}
exit $rc
```

```powershell
$d='.scratch/final-pr'
$env:FREEFALL_PYTHON=(Resolve-Path .tools/test-312/Scripts/python.exe).Path
$env:PYTHONPATH=(Resolve-Path src).Path
function Invoke-ClientCheck($name, $arguments) {
& cargo +1.98.1 @arguments *> "$d/$name.log"
$rc=$LASTEXITCODE
$rc | Set-Content "$d/$name.rc"
Write-Output "$name $rc"
if($rc){Get-Content "$d/$name.log" -Tail 6}
}
Invoke-ClientCheck 'format' @('fmt','--manifest-path','clients/Cargo.toml','--all','--check')
Invoke-ClientCheck 'clippy' @('clippy','--locked','--manifest-path','clients/Cargo.toml','--workspace','--all-targets','--','-D','warnings')
Invoke-ClientCheck 'clippy-windows' @('clippy','--locked','--manifest-path','clients/Cargo.toml','--workspace','--all-targets','--target','x86_64-pc-windows-msvc','--','-D','warnings')
Invoke-ClientCheck 'rust' @('test','--locked','--manifest-path','clients/Cargo.toml')
Invoke-ClientCheck 'release' @('test','--locked','--release','--manifest-path','clients/Cargo.toml','-p','freefall-gate','--test','backtracking')
foreach ($name in 'format','clippy','clippy-windows','rust','release') {if((Get-Content "$d/$name.rc") -ne '0'){exit 1}}
exit 0
```

```powershell
cargo +1.98.1 build --locked --manifest-path clients/Cargo.toml -p freefall-windows --bin freefall-windows
$tests=Get-ChildItem tests/test_desktop_*.py | ForEach-Object FullName
.tools/test-312/Scripts/python.exe -m pytest -p no:cacheprovider --basetemp .scratch/final-pr/desktop-tmp tests/test_windows_desktop.py @tests
.tools/venv/Scripts/ruff.exe check .
.tools/venv/Scripts/ruff.exe format --check .
.tools/venv/Scripts/mypy.exe --python-executable .tools/test-312/Scripts/python.exe
git diff --check
```

The full Windows CI-style rerun and isolated timing retry used the following commands in separate shells.

```powershell
$env:Path="C:\Program Files\Git\usr\bin;"+$env:Path
$env:PYTHONPATH=(Resolve-Path src).Path
$env:PYTHONUTF8='1'
.tools/test-312/Scripts/python.exe -m pytest -p no:cacheprovider --basetemp .scratch/final-pr/win-full-tmp *> .scratch/final-pr/win-ci.log
$rc=$LASTEXITCODE
$rc | Set-Content .scratch/final-pr/win-ci.rc
Get-Content .scratch/final-pr/win-ci.log -Tail 8
exit $rc
```

```powershell
$env:Path="C:\Program Files\Git\usr\bin;"+$env:Path
$env:PYTHONPATH=(Resolve-Path src).Path
$env:PYTHONUTF8='1'
.tools/test-312/Scripts/python.exe -m pytest -p no:cacheprovider --basetemp .scratch/final-pr/win-timing-tmp tests/test_gate_backtracking.py::test_every_deny_pattern_stays_linear_on_adversarial_repeats tests/test_share_personal_data_asks.py::test_long_inputs_stay_fast
```

## Linux

Git checkout with LF line endings, GNU Make, C compiler, uv, Rust 1.98.1, rustfmt, Clippy and the Windows MSVC target installed. The Linux checkout includes the full history of the branch. The separate security run ensures that an earlier test failure cannot prevent the security checks from running.

```bash
make -k ci-security ci-swift
make ci
```

## Live observations

The real Drive run is separate from CI. The recorded application task is the first entry of each JSONL. The harness limits which commands the native client may receive. It never clicks approval buttons. Existing visible Notepad windows are excluded and the observer checks the new editor via Win32. The MP4 shows the panel, not the entire monitor. The last part shows an offline test with simulated replies.

Run the following checks from this evidence directory with Python 3.12. The command that runs the harness requires a disposable Windows desktop, explicit native consent and a signed-in ChatGPT planner. Avoid running it on a desktop containing private information. It captures the first display for the planner. Use Esc twice to stop.

```powershell
python verify.py before.jsonl
python verify.py run.jsonl
foreach($file in 'before.jsonl','run.jsonl') {
    $events = Get-Content $file | ConvertFrom-Json
    @($events | Where-Object { $_.kind -eq 'prompt target' }).Count
}
```

The live command from the repository root used this harness, saved as `harness.py` in this package. Use a fresh tag for another run. The original file name was `.scratch/focus_final.py`.

```powershell
$env:PYTHONPATH="$(Get-Location);$(Get-Location)\src"
.venv/Scripts/python.exe .scratch/focus_final.py group-01
```

Run the temporary notes probe from the repository root using `python .scratch/final-pr/review/file_probe.py` with the project's src directory on PYTHONPATH. See [model-report.md](model-report.md) for exact text-only model prompts.
