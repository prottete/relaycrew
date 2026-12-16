import json
from pathlib import Path
import unittest
from unittest.mock import Mock

from relaycrew import review, run

DATA = json.loads(Path(__file__).with_name("batch.json").read_text())


class HandoffTests(unittest.TestCase):
    def test_two_specialists_and_full_coverage(self):
        result = run(DATA)
        self.assertEqual([a["agent"] for a in result["cards"]], ["identity", "capacity"])
        self.assertEqual(len(result["evidence"]), 5)
        self.assertEqual(result, run(DATA[::-1]))

    def test_retry_then_accept(self):
        def generate(model, role, group):
            return {"refs": [f.ref for f in group], "note": "Check the timeline?"}
        stub = Mock(side_effect=[TimeoutError(), generate("", "", list_of_findings())])
        card = run(DATA[:1], "fake", stub)["cards"][0]
        self.assertEqual((card["mode"], card["attempts"]), ("model", 2))

    def test_invented_reference_falls_back(self):
        fake = Mock(return_value={"refs": ["unknown"], "note": "A guess"})
        card = run(DATA[:1], "fake", fake)["cards"][0]
        self.assertEqual(card["mode"], "fallback")
        self.assertEqual(fake.call_count, 2)
        self.assertEqual(card["priority"], DATA[0]["severity"])

    def test_duplicate_or_malformed_refs(self):
        for refs in [["a", "a"], [1], [], {}, None]:
            self.assertFalse(review({"refs": refs, "note": "ok"}, ["a"]))

    def test_conflicting_ids_fail_closed(self):
        with self.assertRaises(ValueError):
            run(DATA + [dict(DATA[0], summary="different")])

    def test_no_findings(self):
        self.assertEqual(run([])["status"], "clear")

    def test_unknown_source(self):
        with self.assertRaises(ValueError):
            run([dict(DATA[0], source="unsupported")])

    def test_transport_error(self):
        result = run(DATA[:1], "fake", Mock(side_effect=OSError()))
        self.assertEqual(result["cards"][0]["mode"], "fallback")


def list_of_findings():
    from relaycrew import Finding
    return [Finding(**DATA[0])]
