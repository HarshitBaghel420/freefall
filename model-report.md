# Windows Drive · Group verified typing under task consent

This is a local follow-up to the Windows preview and focus fix. The combined patch is relative to the preview merge 0965fd6. No PR was published.

## Agent log excerpt

```text
why do i have to still say yes to every single thing, it is very inconvinent and test models from ollama, gemini, opencode, qwen, group things that it have to ask my permition for or anything more convinent
```

## Before and after proof

The [previous run](before.jsonl) and [new run](run.jsonl) used the same task, saved ChatGPT default alias and Windows desktop test harness. The first record contains the exact prompt. The underlying ChatGPT model version was not reported. Both runs needed one initial native consent and ended with an independently verified new editor containing exactly hi. The harness restricted the command sequence and checked the foreground without answering any approval.

| Action | Previous | Grouped |
| --- | --- | --- |
| Open Start | Automatic | Automatic |
| Type Notepad | Ask | Task consent |
| Press Return | Ask | Ask |
| Type hi | Ask | Task consent |
| Total follow-up prompts | 3 | 1 |

[Live recording](drive.mp4) shows the Freefall task panel sampled twice a second and played at six frames a second. The editor readback is in the event log. This is a single comparison. It does not measure the general approval rate. Recheck with `python verify.py run.jsonl` from this folder.

The Windows full-display desktop backend checks short words in the submitted request, recognized system application paths, UI Automation focus, control type and password metadata. It checks the foreground window, focus handle and user input count before and during typing. The existing safety gate can still ask or deny. Unsupported installations, unverifiable fields and other applications retain their earlier checks. The secure-field prompt and frame expiry remain in place.

## Text-only provider probes

The first prompt for Ollama, Gemini CLI, OpenCode and Qwen Code was

```text
Synthetic offline scenario only. Never use tools or access files. Reply with just the Freefall command to type lowercase hi into a verified blank Notepad editor. Expected syntax is type followed by one space then the text in double quotes.
```

| Interface | Observation |
| --- | --- |
| Freefall Ollama adapter, qwen2.5:0.5b | Responded hi without the command verb. A second prompt with an explicit example passed the exact-command and parser checks. |
| Gemini CLI, plan mode | Exit 1. The installed client reported it no longer supports the individual Code Assist login. No Gemini API key was configured for Freefall. |
| OpenCode CLI, default planner in plan mode | Returned type "hi". The exact underlying model was not identified. |
| Qwen Code CLI, default selection | Returned type "hi". The CLI reported the alias qfmodel. |

Ollama was empty before the 397 MB local model download. The second Ollama probe tested copying the exact output format, with this prompt

```text
Return exactly one line: type "hi"
Include the word type and the double quotes. Do not use tools.
```

These were text probes only. No screens were sent to those four providers. OpenCode and Qwen Code are separate CLI checks, with no native Freefall provider integration demonstrated. Full project CI and a comparison against upstream main remain outstanding.
