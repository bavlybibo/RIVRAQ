"""Replay a fixed source-reported assertion through included ComCat product versions.

This is descriptive *source record agreement*, not an earthquake truth test.
Every observation is derived from versions inside ONE retained HTTP response;
they are not historical complete event snapshots or independent samples.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from rivraq.science import EvidenceError


FIELDS = ("magnitude", "depth", "latitude", "longitude")
MAX_REPLAY_VERSIONS = 128
DELETED_STATUSES = frozenset({"DELETE", "DELETED"})


def _number(value: object) -> Decimal | None:
    if isinstance(value, bool) or value is None or not isinstance(value, (int, float, str)):
        return None
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return None
    return number if number.is_finite() else None


def _magnitude_method(version: dict) -> str | None:
    methods = version.get("reported_method_fields") or {}
    variants = {str(methods[key]).strip().lower() for key in
                ("magnitude-type", "magnitudeType", "magnitude-method")
                if key in methods and str(methods[key]).strip()}
    return next(iter(variants)) if len(variants) == 1 else None


def _location_method(version: dict) -> str | None:
    methods = version.get("reported_method_fields") or {}
    variants = {str(methods[key]).strip().lower() for key in
                ("location-method", "location-method-algorithm", "location-method-class", "cube-location-method")
                if key in methods and str(methods[key]).strip()}
    return "|".join(sorted(variants)) if variants else None


def _comparison(baseline: dict, newer: dict, field: str, baseline_index: bool) -> dict:
    bvalue = (baseline.get("reported_properties") or {}).get(field)
    value = (newer.get("reported_properties") or {}).get(field)
    bnumber, number = _number(bvalue), _number(value)
    if newer.get("status", "").upper() in DELETED_STATUSES:
        state = "WITHDRAWN_PRODUCT"
    elif bnumber is None or number is None:
        state = "INSUFFICIENT_EVIDENCE"
    elif baseline_index:
        state = "BASELINE_OBSERVATION"
    elif field == "magnitude" and (
        _magnitude_method(baseline) is None or _magnitude_method(baseline) != _magnitude_method(newer)
    ):
        state = "INCOMPARABLE_METHOD"
    elif field != "magnitude" and _location_method(baseline) is not None and (
        _location_method(newer) is not None and _location_method(baseline) != _location_method(newer)
    ):
        state = "INCOMPARABLE_METHOD"
    elif bnumber == number:
        state = "AGREES_WITH_BASELINE"
    else:
        state = "REPORTED_VALUE_DIFFERS"
    return {
        "field": field,
        "baseline_reported": bvalue,
        "current_reported": value,
        "status": state,
        "comparison_type": "descriptive-source-reported-values-only",
        "baseline_method": _magnitude_method(baseline) if field == "magnitude" else _location_method(baseline),
        "current_method": _magnitude_method(newer) if field == "magnitude" else _location_method(newer),
    }


def replay_origin_assertions(report: dict, *, source: str, product_type: str, code: str) -> dict:
    """Compare each *included* origin version to the first included version.

    Status differences are not calibrated probabilities or seismic significance.
    Replaying the baseline prevents the UI from confusing consecutive-window
    Claim Passport gates with a persistent source-reported assertion.
    """
    chain = next((item for item in report["chains"] if
                  (item["source"], item["type"], item["code"]) == (source, product_type, code)), None)
    if chain is None:
        raise EvidenceError("Specified source/type/code product chain is not in the retained response")
    versions = chain["versions"]
    if not versions or len(versions) > MAX_REPLAY_VERSIONS:
        raise EvidenceError("Replay requires 1–128 retained versions in a single product chain")
    result = {
        "schema": "rivraq-reported-assertion-replay-v1",
        "event_id": report["event_id"], "source_sha256": report["raw_sha256"],
        "source_url": report["source_url"], "provenance": report["provenance"],
        "product": {"source": source, "type": product_type, "code": code},
        "applicable": product_type == "origin",
        "scope": "First INCLUDED product version compared to later INCLUDED versions from one retained response",
        "upstream_signature_verified": False,
        "complete_previous_event_snapshots": False,
        "scientific_significance_test_performed": False,
        "limitations": (
            "Reported-value agreement is not physical movement, seismic truth, causal inference, "
            "or statistical significance. Unreported methods do not establish scientific comparability. "
            "A later record differing from the first is not proof that the older value was false."
        ),
        "versions": [],
    }
    if product_type != "origin":
        result["limitations"] = "Replay is deliberately restricted to origin products; this product is not an origin estimate."
        return result
    for index, version in enumerate(versions):
        result["versions"].append({
            "update_time": version["update_time"],
            "update_millis": version["update_millis"],
            "status": version["status"],
            "source_json_pointer": version["source_json_pointer"],
            "field_assertions": [_comparison(versions[0], version, field, index == 0) for field in FIELDS],
        })
    latest = result["versions"][-1]["field_assertions"]
    result["latest_status_counts"] = {state: sum(row["status"] == state for row in latest)
                                       for state in ("BASELINE_OBSERVATION", "AGREES_WITH_BASELINE",
                                                     "REPORTED_VALUE_DIFFERS", "INCOMPARABLE_METHOD",
                                                     "INSUFFICIENT_EVIDENCE", "WITHDRAWN_PRODUCT")}
    return result
