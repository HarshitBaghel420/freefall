# Windows Drive review evidence

The submission at fcf38506042f0132a480a3d90dd9f8199dca4b3c is based on a77b949. Files beginning with pr- record the updated Windows checkout and its upstream comparison. The baseline log runs only the failing Windows descriptor test. Both runs reject the initial temporary codex.cmd fixture at line 443, before the hostile cases. Local paths and trailing text on those lines were removed. Whitespace has been normalized.

The remaining files are historical evidence from the earlier preview plus local changes, before porting to main. Publication and pending-check notes in those records describe that earlier point in time. See [full results](checks.md), [historical reproduction](reproduce.md), [provider probes](model-report.md), [partial contributor transcript](agent-excerpts.md) and [planner prompts](prompts.md). The earlier live Drive panel recording and the edited demo do not establish a live pass on the new commit. The test harness was restricted to the Notepad scenario.

To check the recorded results offline, run both commands here.

~~~sh
python verify.py before.jsonl
python verify.py run.jsonl
~~~
