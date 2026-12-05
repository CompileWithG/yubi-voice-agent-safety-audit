# Yubi Engineering Campus Challenge — Problem 4

## One-command run

```bash
make run
```

The command runs a deterministic audit on `sample_calls.jsonl`, writes a redacted event ledger to `artifacts/audit_events.jsonl`, and prints the decision summary. It uses only the Python 3.12 standard library. To run the test suite: `make test`.

## Layout

```
src/safety_audit/    policy compiler, evaluator, immutable audit ledger
tests/               safety, idempotency and adversarial cases
sample_calls.jsonl   small evaluation workload
SUBMISSION.md        required technical report
```

## Operational model

A call transcript is split into ordered turns. The evaluator returns `allow`, `block`, or `handoff`, plus every triggered rule. Blocking rules take precedence over handoff rules. An idempotency key makes repeated delivery of one call safe: a previously committed decision is returned exactly, without appending a duplicate audit event.

At deployment, this stateless evaluator sits behind a queue partitioned by `call_id`; a managed key-value store supplies idempotency and an append-only object store receives hashed, redacted audit events. Rule bundles are versioned and can be shadow-evaluated before activation.
