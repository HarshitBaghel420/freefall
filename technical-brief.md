# Windows Drive requirements and acceptance criteria

*Editorial summary of the contributor’s requests. The [original message excerpts](agent-excerpts.md) preserve the wording of the available selections.*

## Reproduce the focus failure

Run Freefall in Drive mode on Windows with the saved ChatGPT selection. Launch Notepad through Start, confirm that a new blank editor has focus, and type exactly `hi`. Verify the editor contents independently of the planner’s completion message. Leave existing documents untouched.

## Reduce repeated approvals

Scope consent to one Drive task. Group routine typing only while the intended destination can be verified. Keep explicit confirmation for sensitive actions and stop if the destination becomes uncertain. Compare the number of prompts for the same task before and after the change.

## Validate the change

- Test focus loss, cancellation, expired confirmations and sensitive actions. Keep automated regressions offline.
- Compare ChatGPT, Ollama, Gemini, OpenCode and Qwen. Distinguish live desktop execution from text-only command generation and document authentication failures.
- Isolate file operations in temporary storage and record the assertions separately from desktop tests.
- Run the contribution checks, compare failures with upstream where possible, and report the exact revision tested. Include the recording and unresolved issues for maintainer review.
