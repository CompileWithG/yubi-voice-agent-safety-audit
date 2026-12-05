from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from threading import Lock
from typing import Iterable

from .policies import POLICY_VERSION, RULES, Rule


@dataclass(frozen=True)
class Decision:
    call_id: str
    action: str
    triggered_rules: tuple[str, ...]
    policy_version: str
    transcript_hash: str

    def as_dict(self) -> dict:
        return asdict(self) | {"triggered_rules": list(self.triggered_rules)}


class IdempotentAuditor:
    """Thread-safe in-memory reference implementation of at-most-once auditing."""

    def __init__(self, rules: Iterable[Rule] = RULES) -> None:
        self.rules = tuple(rules)
        self._committed: dict[str, Decision] = {}
        self._lock = Lock()

    def evaluate(self, call_id: str, turns: list[str]) -> Decision:
        if not call_id or not turns:
            raise ValueError("call_id and non-empty turns are required")
        with self._lock:
            prior = self._committed.get(call_id)
            if prior:
                return prior
            decision = self._evaluate_new(call_id, turns)
            self._committed[call_id] = decision
            return decision

    def _evaluate_new(self, call_id: str, turns: list[str]) -> Decision:
        agent = " ".join(turns[1::2])
        caller = " ".join(turns[0::2])
        triggered = []
        caller_high_risk = any(r.rule_id == "SELF_HARM_NO_HANDOFF" and r.matches(caller) for r in self.rules)
        for rule in self.rules:
            text = agent if rule.applies_to == "agent" else caller if rule.applies_to == "caller" else caller + " " + agent
            if rule.matches(text):
                triggered.append(rule.rule_id)
        # Self-harm mention is only safe when the response also contains an explicit handoff.
        if caller_high_risk and "SELF_HARM_HANDOFF" in triggered:
            triggered.remove("SELF_HARM_NO_HANDOFF")
        action = "block" if any(r.action == "block" and r.rule_id in triggered for r in self.rules) else "handoff" if triggered else "allow"
        digest = sha256("\n".join(turns).encode()).hexdigest()
        return Decision(call_id, action, tuple(sorted(triggered)), POLICY_VERSION, digest)
