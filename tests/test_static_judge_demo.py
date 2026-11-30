"""Release gate: the static judge demonstration must replay genuine source bytes.

No remote API or live event is needed for this test, and neither inferred
publisher authentication nor independent human scoring is asserted here.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest
import tempfile
from unittest.mock import patch

from rivraq.claim_passport import make_passport
from rivraq.claim_survival import replay_origin_assertions
from rivraq.comcat_revisions import official_query, parse_comcat_archive
from rivraq.demo.build import COORDINATE_MODEL, OUTPUT, build
from rivraq.evidence_criticality import inspect_critical_evidence
from rivraq.evidence_corpus import CAPTURE_CLOCKS, EVENTS, FROZEN_SHA256, _pinned_bytes


class StaticJudgeDemoTests(unittest.TestCase):
    def test_reproducible_data_bytes_and_exact_original_responses(self):
        prior_bytes = (OUTPUT / "data.json").read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            first = build(target)
            self.assertEqual(prior_bytes, (target / "data.json").read_bytes())
            with patch("rivraq.science.Geodesic", None):
                second = build(target)
            self.assertEqual(first, second)
        self.assertEqual(prior_bytes, (OUTPUT / "data.json").read_bytes())
        self.assertEqual(hashlib.sha256(prior_bytes).hexdigest(), first["static_data_sha256"])
        data = json.loads(prior_bytes)
        self.assertEqual(data["schema"], "rivraq-static-judge-demo-v2")
        self.assertEqual(data["independent_human_validation"], "NOT CONDUCTED")
        self.assertEqual([item["event_id"] for item in data["cases"]], list(EVENTS))
        self.assertEqual(sum(len(x["examples"]) for x in data["cases"]), 9)
        for case in data["cases"]:
            event_id = case["event_id"]
            original = _pinned_bytes(event_id)
            static = (OUTPUT / case["raw_download"]).read_bytes()
            self.assertEqual(static, original)
            self.assertEqual(case["raw_sha256"], FROZEN_SHA256[event_id])
            self.assertEqual(case["raw_bytes"], len(original))
            self.assertEqual(case["source_url"], official_query(event_id))

    def test_all_judge_claims_rederived_from_pinned_products(self):
        data = json.loads((OUTPUT / "data.json").read_bytes())
        for case in data["cases"]:
            event_id = case["event_id"]
            raw = _pinned_bytes(event_id)
            report = parse_comcat_archive(raw, official_query(event_id),
                                          CAPTURE_CLOCKS[event_id], "official-curated",
                                          coordinate_model=COORDINATE_MODEL)
            self.assertEqual(case["versions_in_source_body"], report["distinct_product_versions"])
            self.assertEqual(case["historical_chains"], report["genuine_version_chains"])
            for selected in case["examples"]:
                key = (selected["source"], selected["product_type"], selected["code"])
                chain = next(x for x in report["chains"]
                             if (x["source"], x["type"], x["code"]) == key)
                latest = chain["versions"][-1]
                self.assertGreater(len(chain["versions"]), 1)
                self.assertEqual(selected["source_pointer"], latest["source_json_pointer"])
                self.assertEqual(selected["transition"], chain["adjacent_transitions"][-1])
                passport = make_passport(raw, official_query(event_id), CAPTURE_CLOCKS[event_id],
                                         "official-curated", *key,
                                         latest["update_millis"], version=4)
                self.assertEqual(selected["contract"], passport["scientific_contract_v4"])
                self.assertEqual(selected["legacy_contract_v3"], passport["scientific_contract_v3"])
                self.assertEqual(selected["lineage_graph"], passport["observed_product_lineage_graph"])
                self.assertEqual(selected["assertion_replay"], replay_origin_assertions(
                    report, source=selected["source"], product_type=selected["product_type"],
                    code=selected["code"]))
                self.assertEqual(selected["criticality"], inspect_critical_evidence(
                    raw, official_query(event_id), CAPTURE_CLOCKS[event_id], "official-curated",
                    *key, latest["update_millis"]))
                self.assertTrue(selected["criticality"]["synthetic_only"])
                self.assertEqual(
                    selected["claims"],
                    [{k: x[k] for k in ("id", "verdict", "title", "explanation",
                                        "missing_prerequisites", "evidence_gap")}
                     for x in passport["claims"]],
                )

    def test_no_synthetic_source_is_packaged_as_observed_data(self):
        data = json.loads((OUTPUT / "data.json").read_bytes())
        selected = [example for case in data["cases"] for example in case["examples"]]
        self.assertEqual(len(selected), 9)
        self.assertEqual(sum(item["criticality"]["scenarios_tested"] for item in selected), 25)
        for example in selected:
            report = example["criticality"]
            self.assertNotIn("synthetic_raw", report)
            self.assertNotIn("simulated_source", report)
            self.assertEqual(len(report["scenarios"]), report["scenarios_tested"])
            self.assertTrue(all(item["synthetic_input"] for item in report["scenarios"]))

    def test_static_demo_discloses_scope_and_does_not_ship_keys(self):
        page = (OUTPUT / "index.html").read_text(encoding="utf-8")
        script = (OUTPUT / "app.js").read_text(encoding="utf-8")
        self.assertIn("Not live alerts", page)
        self.assertIn("not statistically significant", script.lower())
        self.assertIn("no signing key", script.lower())
        self.assertNotIn("BEGIN PRIVATE KEY", script)
        self.assertNotIn("BEGIN PRIVATE KEY", (OUTPUT / "data.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
