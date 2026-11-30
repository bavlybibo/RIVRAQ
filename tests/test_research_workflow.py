"""Capture integrity, human-label protocol and event-leakage regression."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
from urllib.error import URLError

from rivraq.human_validation import evaluate_external_labels
from rivraq.comcat_revisions import official_query
from rivraq.research_capture import capture_event, profile_receipts
from rivraq.science import EvidenceError


EVENT = "us6000ue3p"
REAL = (Path(__file__).resolve().parents[1] / "data" /
        "comcat_us6000ue3p_superseded_2026-11-29.geojson").read_bytes()


class Response:
    status = 200
    headers = {"Date": "Sun, 29 Nov 2026 23:00:00 GMT", "Content-Type": "application/json"}

    def __init__(self, data=REAL, url=None):
        self.data = data
        self.url = url

    def geturl(self):
        return self.url or "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us6000ue3p&includesuperseded=true"

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self, _limit):
        return self.data


def fixture_row(**changes):
    row = {"case_id": "case-01", "event_id": "us999999aa", "source": "us", "product_type": "origin",
           "code": "us999999aa", "update_millis": 10000, "claim_id": "origin_estimate_revision",
           "reviewer_a": "anonymous-a", "reviewer_b": "anonymous-b",
           "reviewer_a_verdict": "WITHHELD", "reviewer_b_verdict": "WITHHELD",
           "adjudicated_verdict": "WITHHELD", "annotation_protocol_id": "preregistered-01"}
    return {**row, **changes}


class ResearchWorkflowTests(unittest.TestCase):
    def test_one_real_source_body_saved_with_headers_receipt_and_verified_again(self):
        with tempfile.TemporaryDirectory() as private:
            root = Path(private)
            opener = lambda req, timeout: Response()
            first = capture_event(EVENT, root, opener=opener, acquired_at="2026-11-29T23:00:00Z")
            self.assertFalse(first["identical_response_already_saved"])
            self.assertEqual(Path(first["raw_path"]).read_bytes(), REAL)
            self.assertEqual(first["receipt"]["http_status_observed"], 200)
            self.assertFalse(first["receipt"]["publisher_signature_verified"])
            self.assertIn("Date", first["receipt"]["http_response_headers_recorded"])
            second = capture_event(EVENT, root, opener=opener, acquired_at="2026-11-29T23:02:00Z")
            self.assertTrue(second["identical_response_already_saved"])
            counts = profile_receipts(root)
            self.assertEqual(counts["response_bodies"], 1)
            self.assertEqual(counts["strict_http_200_exact_url_receipts"], 1)
            self.assertEqual(counts["older_or_uncertain_http_receipts"], 0)
            self.assertEqual(counts["distinct_events"], 1)
            self.assertEqual(counts["nested_product_versions"], 32)

    def test_corrupted_retained_source_cannot_pass_profile(self):
        with tempfile.TemporaryDirectory() as private:
            root = Path(private)
            result = capture_event(EVENT, root, opener=lambda *_args, **_kwargs: Response())
            Path(result["raw_path"]).write_bytes(b"tampered")  # destructive *test fixture*, scoped temp only
            with self.assertRaisesRegex(EvidenceError, "differ from receipt"):
                profile_receipts(root)

    def test_deleted_request_is_explicit_and_separately_receipted_even_for_same_bytes(self):
        self.assertIn("&includesuperseded=true", official_query(EVENT))
        self.assertNotIn("includedeleted", official_query(EVENT))
        self.assertIn("&includedeleted=true", official_query(EVENT, include_deleted=True))
        self.assertNotIn("includesuperseded", official_query(EVENT, include_deleted=True))
        with tempfile.TemporaryDirectory() as private:
            root = Path(private)
            first = capture_event(EVENT, root, opener=lambda *_a, **_kw: Response())
            explicit = capture_event(EVENT, root, include_deleted=True,
                                     opener=lambda *_a, **_kw: Response(
                                         url=official_query(EVENT, include_deleted=True)))
            self.assertEqual(first["receipt"]["exact_raw_body_sha256"],
                             explicit["receipt"]["exact_raw_body_sha256"])
            self.assertNotEqual(first["receipt_path"], explicit["receipt_path"])
            self.assertTrue(explicit["receipt"]["request_included_deleted"])
            self.assertFalse(first["receipt"]["request_included_deleted"])
            self.assertEqual(explicit["receipt"]["request_comcat_query_mode"],
                             "DELETED_EVENTS_AND_PRODUCTS_NO_SUPERSEDED_HISTORY")
            self.assertEqual(first["receipt"]["request_comcat_query_mode"],
                             "SUPERSEDED_AND_DELETED_PRODUCT_HISTORY")
            self.assertEqual(profile_receipts(root)["response_bodies"], 2)
            self.assertEqual(profile_receipts(root)["distinct_raw_sha256"], 1)

    def test_mismatched_redirect_and_failure_do_not_create_captures(self):
        with tempfile.TemporaryDirectory() as private:
            root = Path(private)
            with self.assertRaisesRegex(EvidenceError, "Redirect"):
                capture_event(EVENT, root, opener=lambda *_args, **_kwargs: Response(url="https://invalid.test/redirect"))
            def offline(*_args, **_kwargs):
                raise URLError("offline")
            with self.assertRaisesRegex(EvidenceError, "no fallback"):
                capture_event(EVENT, root, opener=offline)
            self.assertFalse(list(root.iterdir()))

    def test_fresh_holdout_predictions_scored_with_real_denominator(self):
        rows = [fixture_row(), fixture_row(case_id="case-02", claim_id="raw_body_integrity",
                                           adjudicated_verdict="SUPPORTED",
                                           reviewer_a_verdict="SUPPORTED", reviewer_b_verdict="SUPPORTED")]
        result = evaluate_external_labels(rows, predict=lambda row: "SUPPORTED")
        self.assertEqual(result["assessment_units"], 2)
        self.assertEqual(result["independent_event_cluster_candidates"], 1)
        self.assertEqual(result["false_supported"], 1)
        self.assertEqual(result["false_support_rate_among_supported"], 0.5)
        self.assertEqual(result["supported_coverage"], 1.0)
        self.assertEqual(result["raw_reviewer_agreement_rate"], 1.0)
        self.assertEqual(result["nominal_interreviewer_agreement"]["cohen_unweighted_kappa"], 1.0)
        self.assertEqual(result["event_cluster_error_lens"]["event_clusters_with_any_false_support"], 1)
        self.assertEqual(result["event_cluster_error_lens"]["any_false_support_fraction_exposed_clusters"], 1.0)
        self.assertIn("NOT_BLINDING_VERIFIED", result["status"])

    def test_zero_supported_denominator_is_null_not_zero(self):
        result = evaluate_external_labels([fixture_row()], predict=lambda row: "WITHHELD")
        self.assertIsNone(result["false_support_rate_among_supported"])
        self.assertIsNone(result["event_cluster_error_lens"]["any_false_support_fraction_exposed_clusters"])
        self.assertIsNone(result["nominal_interreviewer_agreement"]["cohen_unweighted_kappa"])
        self.assertEqual(result["nominal_interreviewer_agreement"]["undefined_kappa_reason"],
                         "SINGLE_CATEGORY_FOR_BOTH_RATERS")
        self.assertEqual(result["supported_coverage"], 0.0)

    def test_source_change_error_not_diluted_by_fixed_guardrails_or_hash_checks(self):
        # SYNTHETIC fixture only. A pooled 1/2 false-support result is not the
        # source-change 1/1 result: four withheld-by-design rows do not turn
        # the inference engine into a validated accurate classifier.
        guardrails = ("reconstructed_whole_event_history", "statistically_significant_relocation",
                      "upstream_publisher_authentication", "linked_product_contents_analysed")
        rows = [fixture_row(case_id="source-change")]
        rows += [fixture_row(case_id=f"guard-{idx}", claim_id=claim)
                 for idx, claim in enumerate(guardrails)]
        rows += [fixture_row(case_id="hash-control", claim_id="raw_body_integrity",
                             adjudicated_verdict="SUPPORTED", reviewer_a_verdict="SUPPORTED",
                             reviewer_b_verdict="SUPPORTED")]
        predicted = lambda row: "SUPPORTED" if row["claim_id"] in {
            "origin_estimate_revision", "raw_body_integrity"} else "WITHHELD"
        result = evaluate_external_labels(rows, predict=predicted)
        self.assertEqual(result["false_support_rate_among_supported"], 0.5)
        groups = result["claim_family_separation"]["families"]
        self.assertEqual(groups["source_change"]["false_support_fraction_among_supported"], 1.0)
        self.assertEqual(groups["source_change"]["event_clusters_with_any_false_support"], 1)
        self.assertEqual(groups["local_integrity_control"]["false_support_fraction_among_supported"], 0.0)
        self.assertIsNone(groups["fixed_scope_guardrail"]["false_support_fraction_among_supported"])
        self.assertEqual(groups["fixed_scope_guardrail"]["assessment_units"], 4)

    def test_event_level_risk_is_not_mistaken_for_correlated_claim_row_rate(self):
        rows = [fixture_row(case_id="a", event_id="us999991aa"),
                fixture_row(case_id="b", event_id="us999991aa", claim_id="raw_body_integrity"),
                fixture_row(case_id="c", event_id="us999991bb", claim_id="raw_body_integrity",
                            reviewer_a_verdict="SUPPORTED", reviewer_b_verdict="SUPPORTED",
                            adjudicated_verdict="SUPPORTED"),
                fixture_row(case_id="d", event_id="us999991cc", claim_id="raw_body_integrity")]
        output = evaluate_external_labels(rows, predict=lambda row: (
            "WITHHELD" if row["event_id"] == "us999991cc" else "SUPPORTED"))
        self.assertEqual(output["false_support_rate_among_supported"], 2/3)
        risk = output["event_cluster_error_lens"]
        self.assertEqual(risk["event_clusters_evaluated"], 3)
        self.assertEqual(risk["event_clusters_with_supported_predictions"], 2)
        self.assertEqual(risk["event_clusters_with_any_false_support"], 1)
        self.assertEqual(risk["any_false_support_fraction_all_clusters"], 1/3)
        self.assertEqual(risk["any_false_support_fraction_exposed_clusters"], 0.5)
        self.assertEqual(risk["by_event"]["us999991aa"]["false_supported"], 2)
        self.assertEqual(risk["by_event"]["us999991cc"]["supported_predictions"], 0)

    def test_kappa_catches_systematic_disagreement_and_mixed_protocol_is_blocked(self):
        disagree = [fixture_row(case_id="a", reviewer_a_verdict="WITHHELD",
                                reviewer_b_verdict="SUPPORTED", adjudicated_verdict="SUPPORTED"),
                    fixture_row(case_id="b", claim_id="raw_body_integrity",
                                reviewer_a_verdict="SUPPORTED", reviewer_b_verdict="WITHHELD")]
        result = evaluate_external_labels(disagree, lambda _: "WITHHELD")
        self.assertEqual(result["nominal_interreviewer_agreement"]["observed_agreement_rate"], 0)
        self.assertEqual(result["nominal_interreviewer_agreement"]["cohen_unweighted_kappa"], -1)
        with self.assertRaisesRegex(EvidenceError, "different review protocols"):
            evaluate_external_labels([disagree[0], {**disagree[1],
                                                    "annotation_protocol_id": "unregistered-v2"}],
                                     lambda _: "WITHHELD")
        with self.assertRaisesRegex(EvidenceError, "nonempty annotation protocol"):
            evaluate_external_labels([fixture_row(annotation_protocol_id=" ")],
                                     lambda _: "WITHHELD")
        with self.assertRaisesRegex(EvidenceError, "consistent reviewer identities"):
            evaluate_external_labels([disagree[0], {**disagree[1], "reviewer_b": "third-reviewer"}],
                                     lambda _: "WITHHELD")

    def test_development_event_leakage_and_duplicate_claim_rows_rejected(self):
        with self.assertRaisesRegex(EvidenceError, "development event"):
            evaluate_external_labels([fixture_row(event_id="us6000ue3p")], lambda row: "WITHHELD")
        with self.assertRaisesRegex(EvidenceError, "unique nonempty case identifiers"):
            evaluate_external_labels([fixture_row(), fixture_row()], lambda row: "WITHHELD")
        with self.assertRaisesRegex(EvidenceError, "unknown claim identifier"):
            evaluate_external_labels([fixture_row(claim_id="made_up_claim")],
                                     lambda row: "WITHHELD")
        with self.assertRaisesRegex(EvidenceError, "source-bound nonempty identity"):
            evaluate_external_labels([fixture_row(event_id=" ")], lambda row: "WITHHELD")

    def test_unreviewed_or_fake_double_reviewer_is_rejected(self):
        with self.assertRaisesRegex(EvidenceError, "two distinct"):
            evaluate_external_labels([fixture_row(reviewer_b="anonymous-a")], lambda row: "WITHHELD")
        with self.assertRaisesRegex(EvidenceError, "Adjudication disagrees"):
            evaluate_external_labels([fixture_row(adjudicated_verdict="SUPPORTED")], lambda row: "WITHHELD")
        with self.assertRaisesRegex(EvidenceError, "No external"):
            evaluate_external_labels([], lambda row: "WITHHELD")
