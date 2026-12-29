# Failed-test rerun for Freefall PR #3458

**1 passed, 12 failed.** The downloaded-script test took 395 ms against a 200 ms limit, up from 259 ms in the prior run. All ten backtracking groups reported inputs above 10 ms. In Rust debug, the slow-input check returned the expected non-match but took 10.66 seconds against a five-second limit. The interpreter and Windows spelling test passed on this attempt.

Tested [5b9a31d](https://github.com/HarshitBaghel420/freefall/commit/5b9a31d71fff04754663b4f573bf2adbe4296f3f) on native Windows with Python 3.12.15 and Cargo 1.98.1. Only previously failing cases ran. Rust debug ran first, then Python. Both ran serially with the existing timing limits.

| Case | Previous failure on | Result on 5b9a31d |
| --- | --- | --- |
| Downloaded script at the input cap | 5b9a31d | Fail |
| Backtracking prefix 0 | 4e3c71c | Fail |
| Backtracking prefix 1 | 4e3c71c | Fail |
| Backtracking prefix 2 | 4e3c71c | Fail |
| Backtracking prefix 3 | 4e3c71c | Fail |
| Backtracking prefix 4 | 4e3c71c | Fail |
| Backtracking prefix 5 | 4e3c71c | Fail |
| Backtracking prefix 6 | 4e3c71c | Fail |
| Backtracking prefix 7 | 4e3c71c | Fail |
| Backtracking prefix 8 | 4e3c71c | Fail |
| Backtracking prefix 9 | 4e3c71c | Fail |
| Interpreter and Windows spellings | 4e3c71c | Pass |
| Slowest known inputs | 4e3c71c | Fail |

[Python rerun](python.log) and [Rust debug rerun](rust.log) contain selected test output, assertion details and exit codes. Local paths and unrelated output are omitted. Timings are observations on one machine.

The [prior merged Python run](baseline.log) had 974 passes, two skips and one failure. The [earlier Windows report](../security/README.md) records the ten Python groups and two Rust failures before the merge. The earlier release-mode pass is separate from this debug comparison.

## Reproduce from the repository root in PowerShell

Use the project test environment. Save the adjacent [python-cases.txt](python-cases.txt) in the current directory. Use a fresh temporary path for pytest.

~~~powershell
$env:RUST_TEST_THREADS = '1'
cargo +1.98.1 test --locked --manifest-path clients/Cargo.toml -p freefall-gate --lib -- deny::tests::interpreter_and_windows_spellings_finish_at_the_cap deny::tests::the_slowest_known_inputs_finish_like_python --exact --test-threads=1
$env:PYTHONPATH = "$PWD;$PWD\src"
$env:FREEFALL_TEST_TIMEOUT_S = '600'
$cases = Get-Content ./python-cases.txt
$tempRoot = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
python -m pytest -p no:cacheprovider -o addopts= -vv --tb=short --durations=11 --basetemp $tempRoot @cases
~~~

The general watchdog override does not change the 200 ms downloaded-script assertion, the 10 ms backtracking cap or the five-second Rust slow-input assertion. No full CI or live Drive run was performed for this retest.
