import json
import re
from pathlib import Path

from .engine import Decision

SECRET = re.compile(r"\b(?:\d[ -]?){6}\b|\b\d{3,4}\b")


def append_event(path: Path, decision: Decision) -> None:
    """Append only decision metadata; raw transcripts never enter the audit ledger."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(decision.as_dict(), sort_keys=True) + "\n")
