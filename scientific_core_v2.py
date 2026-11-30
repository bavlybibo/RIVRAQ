"""Semantic-vs-raw source comparison with scientific claim boundaries.

This module is intentionally not a hazard or statistical significance engine.
It preserves full v1 signed-report compatibility and provides independent v2
claims with transparent prerequisites, per-field category and hashes.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

from rivraq.science import Snapshot


PRIMARY = ("magnitude", "latitude", "longitude", "depth_km")
METHOD = ("mag_type",)
UNCERTAINTY = ("magnitude_error", "horizontal_error_km", "depth_error_km")
SOURCE = ("network", "location_source", "magnitude_source")
OBSERVATION = ("station_count", "magnitude_station_count", "azimuthal_gap_deg",
               "nearest_station_distance_deg", "travel_time_residual_rms_s")
METADATA = ("review_status", "source_updated")

GROUPS = (
    ("estimate", PRIMARY),
    ("method", METHOD),
    ("uncertainty", UNCERTAINTY),
    ("source", SOURCE),
    ("observation", OBSERVATION),
    ("metadata", METADATA),
)


def _normalized_number(value: Any) -> Any:
    # JSON numbers such as 5, 5.0, and -0 are semantically equivalent here;
    # the unmodified source-byte SHA-256 continues to preserve their spelling.
    if isinstance(value, (float, int)) and not isinstance(value, bool):
        if value == 0:
            return 0
        if isinstance(value, float) and value.is_integer():
            return int(value)
        return value
    return value


def semantic_fields(record: dict) -> dict[str, Any]:
    observations = record.get("observation_context") or {}
    fields: dict[str, Any] = {"event_id": record["id"]}
    for _, names in GROUPS:
        for field in names:
            origin = observations if field in OBSERVATION else record
            fields[field] = _normalized_number(origin.get(field))
    return fields


def digest(value: dict[str, Any]) -> str:
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False,
                     allow_nan=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _transition(a: dict, b: dict, raw_a: str, raw_b: str) -> dict:
    changes = []
    for group, fields in GROUPS:
        for field in fields:
            if a.get(field) != b.get(field):
                changes.append({"field": field, "category": group,
                                "before": a.get(field), "after": b.get(field)})
    categories = sorted({change["category"] for change in changes})
    estimate = "estimate" in categories
    method = "method" in categories
    if estimate and method:
        classification = "ESTIMATE_AND_METHOD_CHANGE"
    elif estimate:
        classification = "ESTIMATE_CHANGE"
    elif method:
        classification = "METHOD_CHANGE"
    elif "uncertainty" in categories or "observation" in categories:
        classification = "SUPPORTING_SCIENCE_CHANGE"
    elif "source" in categories:
        classification = "SOURCE_ATTRIBUTION_CHANGE"
    elif "metadata" in categories:
        classification = "METADATA_ONLY"
    elif raw_a != raw_b:
        classification = "RAW_FORMAT_OR_UNTRACKED_FIELD_ONLY"
    else:
        classification = "IDENTICAL_BYTES"
    return {"classification": classification, "raw_bytes_changed": raw_a != raw_b,
            "semantic_fields_changed": bool(changes), "changed_categories": categories,
            "field_changes": changes, "changed_field_count": len(changes),
            "estimate_field_count": sum(change["category"] == "estimate" for change in changes),
            "method_changed": method}


def scientific_core_v2(snapshots: list[Snapshot], parsed: list[dict]) -> dict:
    normalized = [semantic_fields(record) for record in parsed]
    raw_digests = [record["raw_sha256"] for record in parsed]
    semantic_digests = [digest(record) for record in normalized]
    measurement_digests = [digest({key: view[key] for key in PRIMARY + METHOD}) for view in normalized]
    adjacent = [
        {"from_view": i, "to_view": i + 1,
         **_transition(normalized[i - 1], normalized[i], raw_digests[i - 1], raw_digests[i])}
        for i in range(1, len(parsed))
    ]
    overall = (_transition(normalized[0], normalized[-1], raw_digests[0], raw_digests[-1])
               if len(parsed) > 1 else None)
    # Check each retained transition, not just endpoints: A -> B -> A can
    # represent two real revisions even though the overall values match.
    qualified_pairs = [
        (a["provenance"] == b["provenance"] == "official-api"
         and a["source_url"] == b["source_url"]
         and b["source_updated"] > a["source_updated"])
        for a, b in zip(parsed, parsed[1:])
    ]
    for transition, qualifies in zip(adjacent, qualified_pairs):
        transition["publisher_update_prerequisites_met"] = qualifies
    captured_qualifies = any(qualified_pairs)
    measured_changed = any(
        qualifies and (transition["estimate_field_count"] or transition["method_changed"])
        for transition, qualifies in zip(adjacent, qualified_pairs)
    )
    magnitude_delta = (parsed[-1]["magnitude"] != parsed[0]["magnitude"]
                       if len(parsed) > 1 else False)
    compatible_method = (len(parsed) > 1 and parsed[0]["mag_type"] == parsed[-1]["mag_type"]
                         and parsed[0]["mag_type"] in {"mw", "mww", "mwc", "mwb", "mwr", "mwp"})
    energy_interpretable = bool(
        compatible_method and magnitude_delta and parsed[0]["magnitude"] is not None
        and parsed[-1]["magnitude"] is not None)
    return {
        "schema": "rivraq-scientific-core-v2",
        "scope": "Only locally captured source views; no reconstructed historic publisher responses",
        "raw_sha256": raw_digests,
        "semantic_sha256": semantic_digests,
        "measurement_sha256": measurement_digests,
        "overall": overall,
        "adjacent_transitions": adjacent,
        "claim_gates": {
            "publisher_record_update_observed": {
                "admissible": bool(captured_qualifies),
                "meaning": "At least one adjacent same-source official-API capture pair has an increased publisher update clock; not a signed publisher attestation."},
            "measured_estimate_change_observed": {
                "admissible": bool(captured_qualifies and measured_changed),
                "meaning": "At least one qualified adjacent real-source transition changed magnitude, method, location or depth."},
            "energy_estimate_ratio_informative": {
                "admissible": energy_interpretable,
                "meaning": "A nonzero magnitude change between two comparable Mw estimators; not a physical change or hazard predictor."},
            "statistically_significant_relocation": {
                "admissible": False,
                "meaning": "No validated publisher covariance/correlation model available to test relocation significance."},
        },
        "limits": [
            "A raw SHA-256 change may be formatting or an untracked property, not a scientific measurement change.",
            "Semantic hashes describe declared parsed fields only, not all scientific meaning in an upstream product.",
            "A magnitude-method switch is not an automatically comparable energy estimate.",
            "No measured numeric difference proves statistical significance or physical movement of a completed event.",
        ],
    }
