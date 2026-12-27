"""Check ordered observations in a saved focus_new.py run, offline."""
from pathlib import Path
import json, sys

def verify(events):
    pairs = [(e["kind"], e["value"]) for e in events]
    steps = [v for k, v in pairs if k == "completed step"]
    assert steps == [1, 2, 3, 4], steps
    assert ("stopped", "outside test scope") not in pairs
    assert ("panel", "Failed") not in pairs
    expected = [("provider", "chatgpt:"), ("notepad", "absent"),
                ("command", "press win"), ("completed step", 1),
                ("preflight", [1, "shell"]), ("command", 'type "Notepad"'),
                ("completed step", 2), ("preflight", [2, "shell"]),
                ("command", "press return"), ("completed step", 3),
                ("notepad", "open"), ("preflight", [3, "blank notepad"]),
                ("command", 'type "hi"'), ("completed step", 4),
                ("notepad", "exact hi"), ("panel", "Finished")]
    offset = 0
    for item in expected:
        offset = pairs.index(item, offset) + 1

if __name__ == "__main__":
    path = Path(sys.argv[1])
    events = [json.loads(line) for line in path.read_text().splitlines()]
    verify(events)
    print("PASS: shell, new blank Notepad, acknowledged typing, exact hi and Finished")
    for omit in ("preflight", "completed step", "notepad", "command", "panel"):
        try:
            verify([e for e in events if e["kind"] != omit])
        except (ValueError, AssertionError):
            print("PASS: incomplete record refused without", omit)
        else:
            raise AssertionError(omit)
