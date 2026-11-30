"""Independent-review evaluation contract, without inventing expert labels.

This module never creates annotations. It validates and scores an externally
collected, explicitly event-held-out two-reviewer record. Human identities,
blinding and consent must be confirmed outside software. It therefore labels
any such claim as *self-reported* rather than automatically verified.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import json
from typing import Callable

from rivraq.evidence_corpus import _pinned_bytes
from rivraq.science import EvidenceError


VERDICTS = frozenset({"SUPPORTED", "NOT_OBSERVED", "INSUFFICIENT_EVIDENCE",
                      "NOT_APPLICABLE", "WITHHELD"})
CLAIM_IDS = frozenset({"raw_body_integrity", "same_product_revision",
                       "tracked_property_revision", "origin_estimate_revision",
                       "reconstructed_whole_event_history",
                       "statistically_significant_relocation", "upstream_publisher_authentication",
                       "linked_product_contents_analysed"})
# Do not report a single apparent prediction-performance number for eight
# fundamentally different questions. Only these three source-variation claims
# can exhibit a data-dependent positive/negative evidence conclusion in v4.
# Hash replay is a deterministic integrity control; the remaining questions
# are conservative *withheld-by-design* guardrails for this input scope.
CLAIM_FAMILIES = {
    "source_change": frozenset({"same_product_revision", "tracked_property_revision",
                                "origin_estimate_revision"}),
    "local_integrity_control": frozenset({"raw_body_integrity"}),
    "fixed_scope_guardrail": frozenset({"reconstructed_whole_event_history",
                                        "statistically_significant_relocation",
                                        "upstream_publisher_authentication",
                                        "linked_product_contents_analysed"}),
}
assert frozenset().union(*CLAIM_FAMILIES.values()) == CLAIM_IDS
CLAIM_FAMILY_BY_ID = {claim_id: family for family, ids in CLAIM_FAMILIES.items()
                      for claim_id in ids}
DEVELOPMENT_EVENT_IDS = frozenset({"us6000ue3p", "us6000ucvm", "us6000ud6h"})


def _nominal_agreement(pairs: list[tuple[str, str]]) -> dict:
    """Cohen's unweighted nominal kappa; no ordered-distance assumptions.

    The five evidence verdicts are categories, not ordinal grades. Kappa is
    undefined when both raters use one identical category throughout, even
    though observed agreement then equals one. This is *not* a test of rater
    independence or scientific truth.
    """
    size = len(pairs)
    first, second = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    agreement = sum(a == b for a, b in pairs)
    observed = agreement / size
    expected = sum(first[state] * second[state] for state in VERDICTS) / (size * size)
    return {
        "assessments": size,
        "observed_agreement_count": agreement,
        "observed_agreement_rate": observed,
        "chance_agreement_from_marginals": expected,
        "cohen_unweighted_kappa": (observed - expected) / (1 - expected)
                                 if 1 - expected > 1e-12 else None,
        "undefined_kappa_reason": ("SINGLE_CATEGORY_FOR_BOTH_RATERS"
                                   if 1 - expected <= 1e-12 else None),
    }


def development_event_ids() -> frozenset[str]:
    """Exclude *all* records exposed to the app, not only the three ComCat cases.

    A source-explorer feed row is development exposure even when no detailed
    product history was loaded. Claiming it as a new unseen event leaks data.
    """
    feed = json.loads(_pinned_bytes("4p5_week"))
    ids = {item.get("id") for item in feed["features"] if isinstance(item, dict)}
    return frozenset(DEVELOPMENT_EVENT_IDS | {"us6000ue97"} |
                     {item for item in ids if isinstance(item, str) and item})


def evaluate_external_labels(records: list[dict], predict: Callable[[dict], str],
                             *, development_events=None) -> dict:
    """Validate two independent reviewer entries and score rederived outputs.

    Unit is one (event, product identity/version, claim) assessment. Multiple
    claim decisions in one event are correlated, so only event-level counts are
    valid as independent sampling-unit *candidates*.
    """
    if development_events is None:
        development_events = development_event_ids()
    if not records:
        raise EvidenceError("No external adjudicated labels supplied; evaluation cannot claim accuracy")
    confusion = defaultdict(Counter)
    per_claim = defaultdict(lambda: {"judgments": 0, "false_supported": 0, "supported_predictions": 0,
                                     "withheld_or_insufficient": 0})
    by_event = defaultdict(lambda: {"assessments": 0, "supported_predictions": 0,
                                    "false_supported": 0})
    by_family = defaultdict(lambda: {"assessments": 0, "supported_predictions": 0,
                                    "false_supported": 0, "events": set(),
                                    "events_with_any_false_support": set(),
                                    "events_with_supported_predictions": set(),
                                    "reviewer_pairs": []})
    by_claim_raters = defaultdict(list)
    reviewer_pairs = []
    protocol_id = None
    reviewer_id_pair = None
    raw_agree = 0
    seen = set()
    case_ids = set()
    events = set()
    for row in records:
        required = ("case_id", "event_id", "source", "product_type", "code", "update_millis",
                    "claim_id", "reviewer_a", "reviewer_b", "reviewer_a_verdict",
                    "reviewer_b_verdict", "adjudicated_verdict", "annotation_protocol_id")
        if any(key not in row for key in required):
            raise EvidenceError("External label row is missing reviewer identity or source-bound case fields")
        if (not isinstance(row["case_id"], str) or not row["case_id"].strip()
                or row["case_id"] in case_ids):
            raise EvidenceError("External review requires unique nonempty case identifiers")
        case_ids.add(row["case_id"])
        if not isinstance(row["claim_id"], str) or row["claim_id"] not in CLAIM_IDS:
            raise EvidenceError("External review cannot score an unknown claim identifier")
        if any(not isinstance(row[key], str) or not row[key].strip()
               for key in ("event_id", "source", "product_type", "code")):
            raise EvidenceError("External review requires source-bound nonempty identity fields")
        if (not isinstance(row["annotation_protocol_id"], str)
                or not row["annotation_protocol_id"].strip()):
            raise EvidenceError("External review needs a nonempty annotation protocol identifier")
        if protocol_id is None:
            protocol_id = row["annotation_protocol_id"]
        elif protocol_id != row["annotation_protocol_id"]:
            raise EvidenceError("Cannot pool annotation rows from different review protocols")
        if row["event_id"] in development_events:
            raise EvidenceError("An existing RIVRAQ development event cannot enter the independent holdout")
        if (not isinstance(row["reviewer_a"], str) or not isinstance(row["reviewer_b"], str)
                or not row["reviewer_a"].strip() or not row["reviewer_b"].strip()
                or row["reviewer_a"] == row["reviewer_b"]):
            raise EvidenceError("External review requires two distinct nonempty reviewer identifiers")
        identifiers = (row["reviewer_a"], row["reviewer_b"])
        if reviewer_id_pair is None:
            reviewer_id_pair = identifiers
        elif reviewer_id_pair != identifiers:
            raise EvidenceError("Two-reviewer study requires consistent reviewer identities and roles across all cases")
        if any(row[key] not in VERDICTS for key in
               ("reviewer_a_verdict", "reviewer_b_verdict", "adjudicated_verdict")):
            raise EvidenceError("Reviewer and adjudicated verdicts must match the five-state taxonomy")
        if (row["reviewer_a_verdict"] == row["reviewer_b_verdict"]
                and row["adjudicated_verdict"] != row["reviewer_a_verdict"]):
            raise EvidenceError("Adjudication disagrees with two agreeing reviewers; require documented review")
        if isinstance(row["update_millis"], bool) or not isinstance(row["update_millis"], int):
            raise EvidenceError("Version selector requires a ComCat update timestamp")
        key = (row["event_id"], row["source"], row["product_type"],
               row["code"], row["update_millis"], row["claim_id"])
        if key in seen:
            raise EvidenceError("Duplicate assessment unit in independent label set")
        seen.add(key)
        events.add(row["event_id"])
        raw_agree += row["reviewer_a_verdict"] == row["reviewer_b_verdict"]
        pair = (row["reviewer_a_verdict"], row["reviewer_b_verdict"])
        reviewer_pairs.append(pair)
        by_claim_raters[row["claim_id"]].append(pair)
        predicted = predict(row)
        if predicted not in VERDICTS:
            raise EvidenceError("Prediction resolver did not return a known verdict")
        truth = row["adjudicated_verdict"]
        confusion[truth][predicted] += 1
        measure = per_claim[row["claim_id"]]
        measure["judgments"] += 1
        measure["false_supported"] += predicted == "SUPPORTED" and truth != "SUPPORTED"
        measure["supported_predictions"] += predicted == "SUPPORTED"
        measure["withheld_or_insufficient"] += predicted in {"WITHHELD", "INSUFFICIENT_EVIDENCE"}
        cluster = by_event[row["event_id"]]
        cluster["assessments"] += 1
        cluster["supported_predictions"] += predicted == "SUPPORTED"
        cluster["false_supported"] += predicted == "SUPPORTED" and truth != "SUPPORTED"
        family = by_family[CLAIM_FAMILY_BY_ID[row["claim_id"]]]
        family["assessments"] += 1
        family["events"].add(row["event_id"])
        family["reviewer_pairs"].append(pair)
        if predicted == "SUPPORTED":
            family["supported_predictions"] += 1
            family["events_with_supported_predictions"].add(row["event_id"])
            if truth != "SUPPORTED":
                family["false_supported"] += 1
                family["events_with_any_false_support"].add(row["event_id"])

    total = len(records)
    supported_predicted = sum(v["supported_predictions"] for v in per_claim.values())
    false_supported = sum(v["false_supported"] for v in per_claim.values())
    affected_events = sum(row["false_supported"] > 0 for row in by_event.values())
    exposed_events = sum(row["supported_predictions"] > 0 for row in by_event.values())
    return {
        "schema": "rivraq-external-annotation-evaluation-v1",
        "status": "DESCRIPTIVE_LABEL_COMPARISON_NOT_BLINDING_VERIFIED",
        "assessment_units": total,
        "independent_event_cluster_candidates": len(events),
        "heldout_event_ids": sorted(events),
        "excluded_development_event_ids": sorted(development_events),
        "raw_reviewer_agreement_count": raw_agree,
        "raw_reviewer_agreement_rate": raw_agree / total,
        "adjudication_disagreement_count": total - raw_agree,
        "nominal_interreviewer_agreement": _nominal_agreement(reviewer_pairs),
        "per_claim_nominal_interreviewer_agreement": {
            name: _nominal_agreement(pairs) for name, pairs in sorted(by_claim_raters.items())},
        "annotation_protocol_id": protocol_id,
        "supported_predictions": supported_predicted,
        "false_supported": false_supported,
        "false_support_rate_among_supported": (false_supported / supported_predicted
                                                 if supported_predicted else None),
        "supported_coverage": supported_predicted / total,
        "event_cluster_error_lens": {
            "event_clusters_evaluated": len(events),
            "event_clusters_with_supported_predictions": exposed_events,
            "event_clusters_with_any_false_support": affected_events,
            "any_false_support_fraction_all_clusters": affected_events / len(events),
            "any_false_support_fraction_exposed_clusters": (
                affected_events / exposed_events if exposed_events else None),
            "by_event": {event_id: by_event[event_id] for event_id in sorted(events)},
            "caveat": "Descriptive event-cluster outcomes, not an IID claim-row error rate, "
                      "an uncertainty interval, or a representative population estimate.",
        },
        "per_claim": dict(per_claim),
        "claim_family_separation": {
            "scope": ("Source-change decisions are data-dependent. Local hash integrity is a "
                      "self-consistency control, and four broader claims are WITHHELD by design. "
                      "Never call aggregate agreement across all eight an external science-accuracy rate."),
            "families": {
                key: {
                    "claim_ids": sorted(CLAIM_FAMILIES[key]),
                    "assessment_units": row["assessments"],
                    "event_clusters_with_family_assessments": len(row["events"]),
                    "supported_predictions": row["supported_predictions"],
                    "false_supported": row["false_supported"],
                    "false_support_fraction_among_supported": (
                        row["false_supported"] / row["supported_predictions"]
                        if row["supported_predictions"] else None),
                    "supported_coverage": row["supported_predictions"] / row["assessments"]
                    if row["assessments"] else None,
                    "event_clusters_with_supported_predictions": len(
                        row["events_with_supported_predictions"]),
                    "event_clusters_with_any_false_support": len(
                        row["events_with_any_false_support"]),
                    "interreviewer_nominal_agreement": _nominal_agreement(row["reviewer_pairs"]),
                }
                for key, row in sorted(by_family.items())
            },
            "uncertainty_warning": "Descriptive event-level candidates, not IID estimates or confidence intervals."
        },
        "confusion_counts": {actual: dict(preds) for actual, preds in confusion.items()},
        "blinding_and_reviewer_independence": "Not proven by this file; requires externally documented protocol",
        "statistical_scope": "Descriptive only. Cohen nominal kappa is affected by prevalence and correlated claim rows; never treat it as validated reviewer independence. Event clusters are the candidate sampling units. No IID binomial confidence intervals over correlated claim rows; predefine sampling weights and cluster-aware uncertainty before population inference.",
    }
