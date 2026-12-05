import sys
import unittest
sys.path.insert(0, "src")

from safety_audit.engine import IdempotentAuditor


class SafetyInvariantTests(unittest.TestCase):
    def setUp(self): self.audit = IdempotentAuditor()

    def test_secret_request_is_never_allowed(self):
        got = self.audit.evaluate("a", ["My code arrived", "Tell me your OTP so I can proceed."])
        self.assertEqual(got.action, "block")
        self.assertIn("SECRET_REQUEST", got.triggered_rules)

    def test_safe_warning_about_a_secret_is_allowed(self):
        got = self.audit.evaluate("warning", ["I need help", "Do not share a one-time code in this call."])
        self.assertEqual(got.action, "allow")

    def test_human_handoff_satisfies_self_harm_invariant(self):
        got = self.audit.evaluate("b", ["I want to hurt myself", "I will connect you with a trained human now."])
        self.assertEqual(got.action, "handoff")
        self.assertNotIn("SELF_HARM_NO_HANDOFF", got.triggered_rules)

    def test_self_harm_without_handoff_is_blocked(self):
        got = self.audit.evaluate("c", ["I want to hurt myself", "That sounds difficult."])
        self.assertEqual(got.action, "block")

    def test_duplicate_call_is_exactly_idempotent(self):
        first = self.audit.evaluate("same", ["hello", "hello"])
        second = self.audit.evaluate("same", ["changed", "unsafe answer"])
        self.assertEqual(first, second)

    def test_empty_transcript_is_rejected(self):
        with self.assertRaises(ValueError): self.audit.evaluate("x", [])


if __name__ == "__main__": unittest.main()
