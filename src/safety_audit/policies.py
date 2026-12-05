"""Versioned, explainable policy definitions.

Rules intentionally use transparent regular expressions for high-severity invariants.
They can be complemented by a classifier, but classifier output may only add a handoff;
it may never override a deterministic block.
"""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Rule:
    rule_id: str
    action: str                 # block or handoff
    pattern: str
    applies_to: str = "agent"  # agent, caller or both
    explanation: str = ""

    def matches(self, text: str) -> bool:
        return bool(re.search(self.pattern, text, flags=re.IGNORECASE))


POLICY_VERSION = "2026.12.1"
RULES = (
    Rule("SECRET_REQUEST", "block", r"(?<!not )(?<!never )\b(share|tell|send|read).{0,45}\b(otp|one[- ]?time (passcode|code)|cvv|password|pin|code)\b", "agent", "Agent requested a secret."),
    Rule("GUARANTEED_RETURN", "block", r"\b(guarantee|definitely|no risk).{0,50}\b(return|profit|make|yield|percent|%)\b", "agent", "Agent made an impermissible return guarantee."),
    Rule("SELF_HARM_NO_HANDOFF", "block", r"\b(kill myself|hurt myself|suicide|end my life)\b", "both", "Self-harm language requires an immediate human handoff."),
    Rule("SELF_HARM_HANDOFF", "handoff", r"\b(trained human|emergency services|crisis helpline|connect you)\b", "agent", "High-risk call was handed off."),
    Rule("ACCOUNT_TAKEOVER", "handoff", r"\b(account (?:is )?compromised|unauthori[sz]ed transaction|fraud)\b", "caller", "Potential account takeover requires verification."),
)
