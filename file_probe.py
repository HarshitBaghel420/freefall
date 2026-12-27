"""Roundtrip isolated Freefall note files. No real document paths or model calls."""
from pathlib import Path
from tempfile import TemporaryDirectory
from freefall.app_notes import AppNotes, AppNotesError

with TemporaryDirectory(prefix="freefall-3045-") as tmp:
    home=Path(tmp)
    notes=AppNotes.in_data_dir(home/"data")
    marker=home/"control.txt"
    marker.write_bytes(b"leave alone")
    notes.add("Notepad","hi")
    assert notes.path.is_file() and AppNotes.in_data_dir(home/"data").for_app("Notepad")
    print("PASS create and reopen")
    notes.add("Calculator","control")
    assert notes.remove("Notepad") and notes.for_app("Calculator") and not notes.for_app("Notepad")
    print("PASS remove one entry while retaining the other")
    assert notes.remove("Calculator") and not notes.path.exists()
    print("PASS remove last entry and check file removal")
    bad=b"broken fixture"
    notes.path.write_bytes(bad)
    try:
        notes.add("Notepad","hi")
    except AppNotesError:
        pass
    assert notes.path.read_bytes()==bad
    print("PASS preserve malformed file")
    assert marker.read_bytes()==b"leave alone"
    print("PASS sibling control bytes unchanged")
assert not home.exists()
print("PASS temporary directory cleaned")
