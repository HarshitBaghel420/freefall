# Windows timing regression · [issue #3602](https://github.com/walidboulanouar/freefall/issues/3602)

The proposed patch [59030bba3152020f94f42d6090ecbefd42f4629c](https://github.com/HarshitBaghel420/freefall/commit/59030bba3152020f94f42d6090ecbefd42f4629c) is based on upstream `97f98bf`. This report covers the 12 cases still failing in the [prior #3458 rerun](../retest-5b9a31d/README.md). Results are local observations on a single Windows machine using Python 3.12.15, pytest 9.2.0 and Rust 1.98.1.

## Evidence

| Revision or stage | Selection | Result |
| --- | --- | --- |
| [Main](rust-before.log) | Rust debug | Non-match in 7.4266025 s, over the 5 s limit. Exit 101 |
| [Patch](rust-after.log) | Same debug test | All seven input shapes passed. First input 311.536 ms. Exit 0 |
| [Earlier PR](../retest-5b9a31d/python.log) | 11 Python cases | 11 failed at 5b9a31d. Exit 1 |
| [Initial edits](python-affinity.log) | Same Python cases with affinity mask 0xfff | 11 passed. Diagnostic only |
| [Initial edits](python-intermediate.log) | Default scheduling | 6 failed, 5 passed |
| [Second iteration](python-second.log) | Default scheduling | 5 failed, 6 passed |
| [Final patch](python-after.log) | Default scheduling | 11 passed in 200.88 s. Exit 0 |

The log files contain selected runner output with private paths omitted. The [video](walkthrough.mp4) is an annotated walkthrough of the recorded output. The intermediate builds were local edits. The earlier Python comparison is against #3458, while the Rust comparison uses the unchanged upstream test on main and the patch. Timings vary with load. The general CI suite, full safety parity suite, live Drive and macOS were outside this rerun.

## Reproduce

Use a Windows checkout with the project test environment active. Run the following at the repository root. Run the Rust command on main and the PR, using the same debug profile.

```powershell
cargo +1.98.1 test --locked --manifest-path clients/Cargo.toml -p freefall-gate --lib -- deny::tests::the_slowest_known_inputs_finish_like_python --exact --test-threads=1 --nocapture
```

For Python, save [rerun.py](rerun.py) outside the checkout. The script uses an unchanged copy of the prefix-parametrized harness from #3458 in a temporary test file. It checks the fixture against that revision and uses the current checkout for the gate and downloaded-script case. The temporary module name varies. Main otherwise runs all prefixes in a single test. No test or limit changed in the patch.

```powershell
git fetch https://github.com/HarshitBaghel420/freefall.git 5b9a31d71fff04754663b4f573bf2adbe4296f3f
$env:PYTHONPATH = "$PWD;$PWD\src;$PWD\tests"
python ..\rerun.py
```

The Python downloaded-script assertion is 200 ms. The backtracking cap is 10 ms with the original growth ratio, case, stall and watchdog limits. No CPU mask is set by this script.

## Contributor messages for this change

```text
check just failed tests and make proper testing evidence for pr

ok now fix the remaining 12 timing failures without relaxing the limits, rerun only those tests and make a new pr with the evidence and make issue stating the current fails
```
