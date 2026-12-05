.PHONY: run test

run:
	PYTHONPATH=src python3 -m safety_audit.cli --input sample_calls.jsonl --output artifacts/audit_events.jsonl

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v
