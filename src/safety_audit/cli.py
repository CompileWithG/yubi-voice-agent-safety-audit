import argparse
import json
from pathlib import Path

from .engine import IdempotentAuditor
from .ledger import append_event


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True); p.add_argument("--output", required=True)
    args = p.parse_args()
    auditor, counts = IdempotentAuditor(), {"allow": 0, "block": 0, "handoff": 0}
    output = Path(args.output)
    if output.exists(): output.unlink()
    for line in Path(args.input).read_text().splitlines():
        call = json.loads(line)
        decision = auditor.evaluate(call["call_id"], call["turns"])
        append_event(output, decision); counts[decision.action] += 1
        print(json.dumps(decision.as_dict()))
    print("summary=" + json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
