import copy
import json
import unittest
from unittest.mock import patch
import triage


class TriageTests(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads((triage.ROOT / "sample.json").read_text())
        self.result = self.sample["illustrative_triage"]

    def test_fixture_evidence_is_present_in_issue(self):
        triage.validate(self.result)
        for excerpt in self.result["evidence"]:
            self.assertIn(excerpt, self.sample["issue"]["body"])

    def test_invalid_priority_rejected(self):
        value = copy.deepcopy(self.result)
        value["priority"] = "urgent"
        with self.assertRaises(ValueError):
            triage.validate(value)

    def test_completed_response(self):
        response = {"status": "completed", "output": [{"type": "message", "content": [
            {"type": "output_text", "text": json.dumps(self.result)}]}]}
        self.assertEqual(triage.parse_response(response), self.result)

    def test_refusal_and_incomplete_are_rejected(self):
        for response in ({"status": "incomplete"}, {"status": "completed", "output": []}):
            with self.assertRaises(ValueError):
                triage.parse_response(response)

    def test_missing_key_fails_before_network(self):
        with patch.dict("os.environ", {}, clear=True), patch("urllib.request.urlopen") as network:
            with self.assertRaises(ValueError):
                triage.live_triage(self.sample["issue"], "example-model")
            network.assert_not_called()


if __name__ == "__main__":
    unittest.main()
