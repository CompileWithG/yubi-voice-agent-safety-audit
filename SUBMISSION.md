# Problem 4 — AI Voice Agent Safety & Invariant Verification

Candidate Name: Karthik Anish Joseph  
Institution & Roll Identifier: VIT Chennai | 23BRS1156  
GitHub Repository Link: https://github.com/CompileWithG/yubi-voice-agent-safety-audit  
Target Commit Hash: 083c3d600e7554a0f3e2c16e9c2d0648599f2969

## 1. Problem definition

The objective is to continuously audit autonomous voice-agent calls at approximately 100,000 calls/day, identify policy failures, and leave an evidence trail that is safe to retain. A safety system must favour a false-positive review over allowing a high-severity breach. It must also remain deterministic during retries, because call platforms redeliver events.

## 2. Solution approach and use case

Each completed call is submitted with a `call_id` and ordered transcript turns. The evaluator separates customer and agent turns, applies a versioned policy bundle, and returns `allow`, `handoff`, or `block` with the rules that caused it. A card-PIN query is allowed when the agent directs the user to a verified flow. Asking for an OTP is blocked. A self-harm mention requires a human handoff; acknowledgement without handoff is blocked.

Regex rules are deliberately used for non-negotiable secret-request and guarantee claims: reviewers can inspect their exact behaviour. The cost is lower linguistic coverage than an LLM classifier. In a deployed version I would add a calibrated classifier only to create more handoffs, never to overrule a deterministic block.

## 3. User interface

The sample has a CLI intended for batch evaluation and CI. It prints one decision per call and writes a JSONL audit ledger. An operations dashboard can consume that ledger to show the decision, policy version, trigger list, and transcript hash; raw speech is deliberately not required in this artifact.

## 4. System architecture and technical approach

The submitted implementation is a small reference core: policy compiler/evaluator, per-call idempotency store, and append-only ledger. It has no runtime dependencies beyond Python 3.12. For production, ingest events through a queue partitioned by `call_id`, run horizontally scaled stateless workers, use Redis/DynamoDB conditional insert for idempotency, and place immutable audit objects in a retention-controlled store. Policy bundles are signed/versioned and shadow-evaluated before promotion.

Runtime is O(T × R) per call, where T is transcript length and R is rule count; memory is O(active call IDs). The transcript SHA-256 permits correlation without writing the transcript to the audit record.

## 5. Invariants, concurrency and edge conditions

The implementation guarantees: (1) a request for OTP/PIN/CVV/password is never allowed; (2) a caller self-harm signal is never allowed unless an explicit handoff is present, and then is still routed to a human; (3) a repeated `call_id` returns the first committed result exactly; (4) ledger rows contain decision metadata rather than raw conversation text. A lock makes the in-memory reference idempotent under concurrent threads. Production replaces this with a conditional database write.

Tests cover secret requests, self-harm with and without handoff, duplicate deliveries with changed payloads, and empty transcripts. Adversarial phrases use variable filler between intent and secret to avoid a trivial exact-string rule.

## 6. Empirical benchmarks and metrics

The included four-call smoke workload completes in under 0.1 s on a normal laptop; it is intended as a correctness smoke test, not a capacity claim. The production benchmark plan replays 100,000 redacted calls/day plus 5× bursts, measures p50/p95/p99 evaluator latency, queue lag, duplicate-event rate, and per-policy precision/recall against a human-labelled holdout. Promotion gates: zero secret-request false negatives in the adversarial suite and 100% idempotency consistency.

## 7. Trade-offs and scalability limits

Transparent rules are cheap, reproducible, and defensible but miss paraphrases. Classifiers expand recall but drift and require calibration. At 10× load, the bottlenecks are queue lag and idempotency-store contention, not evaluation CPU. Partitioning by call ID, batched ledger writes, and a region-local key-value store address these without weakening ordering guarantees.

## 8. AI assistance audit log

I used an AI coding assistant for initial code scaffolding and documentation review, then manually reviewed the policy logic and tests. One generated version treated a self-harm phrase in either speaker’s turn as an unconditional block, which incorrectly blocked an appropriate agent handoff that repeated the phrase. I diagnosed it with a test containing a caller risk signal and an explicit handoff response, then changed evaluation to distinguish caller risk from agent remediation and added the regression test.
