"""Version-aware ComCat *product* evidence; never reconstructed event history.

Official `includesuperseded=true` returns product versions and deleted entries.
Product identity is (source, type, code, updateTime). A history of product
objects is NOT a sequence of complete historical event GeoJSON responses.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
import re
from typing import Any

from rivraq.science import EvidenceError, geographic_distance, great_circle_km


MAX_COMCAT_BYTES = 5_000_000
MAX_PRODUCT_OBJECTS = 5_000
MAX_CHAINS_SHOWN = 120
FOCUS_FIELDS = (
    "magnitude", "magnitude-type", "magnitudeType", "latitude", "longitude",
    "depth", "depth-km", "evaluation-status", "evaluationStatus",
    "eventtime", "eventsource", "eventsourcecode", "origin-time",
    "review-status", "version", "maxmmi",
)
KEY_PATTERN = re.compile(r"^[A-Za-z0-9_-]{3,48}$")
DELETED_STATUSES = frozenset({"DELETE", "DELETED"})
MAGNITUDE_METHOD_FIELDS = ("magnitude-type", "magnitudeType", "magnitude-method")
LOCATION_METHOD_FIELDS = ("location-method", "location-method-algorithm",
                          "location-method-class", "cube-location-method")
METHOD_FIELDS = MAGNITUDE_METHOD_FIELDS + LOCATION_METHOD_FIELDS + ("evaluation-mode",)
SCIENTIFIC_NUMERIC_FIELDS = frozenset({"magnitude", "latitude", "longitude", "depth", "depth-km"})
SCIENTIFIC_TIME_FIELDS = frozenset({"eventtime", "origin-time"})


def official_query(event_id: str, *, include_deleted: bool = False) -> str:
    if not isinstance(event_id, str) or not KEY_PATTERN.fullmatch(event_id):
        raise EvidenceError("Invalid USGS event ID")
    # The FDSN API explicitly makes these query flags mutually exclusive.
    # includesuperseded=true already includes deleted *products*; the alternate
    # mode asks for deleted *events* too but does NOT include superseded history.
    version_scope = "includedeleted=true" if include_deleted else "includesuperseded=true"
    return ("https://earthquake.usgs.gov/fdsnws/event/1/query?"
            f"format=geojson&eventid={event_id}&{version_scope}")


def _clock(value: Any) -> str:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise EvidenceError("Invalid ComCat product update timestamp")
    try:
        return datetime.fromtimestamp(value / 1000, tz=timezone.utc).isoformat().replace("+00:00", "Z")
    except (OverflowError, OSError, ValueError) as exc:
        raise EvidenceError("Out-of-range ComCat product update timestamp") from exc


def _field_value(value: Any) -> str | None:
    if isinstance(value, bool) or value is None or isinstance(value, (list, dict)):
        return None
    if isinstance(value, (int, float)) and not math.isfinite(value):
        return None
    if isinstance(value, (str, int, float)):
        return str(value)[:90]
    return None


def _fields(product: dict) -> dict[str, str]:
    src = product.get("properties")
    if not isinstance(src, dict):
        return {}
    result = {}
    for key in FOCUS_FIELDS:
        if key in src:
            value = _field_value(src[key])
            if value is not None:
                result[key] = value
    return result


def _field_states(product: dict) -> dict[str, str]:
    """An unavailable value is not a measured zero or an observed change.

    Preserve the distinction in the *comparison contract*: an absent key, an
    explicit JSON null, an unexpected non-scalar value and a measured scalar
    have materially different evidentiary meanings.
    """
    props = product.get("properties")
    if not isinstance(props, dict):
        props = {}
    states = {}
    for field in FOCUS_FIELDS:
        if field not in props:
            states[field] = "ABSENT"
        elif props[field] is None:
            states[field] = "NULL"
        elif _field_value(props[field]) is None:
            states[field] = "UNSUPPORTED_TYPE"
        else:
            states[field] = "PRESENT"
    return states


def _reported_method_view(product: dict) -> tuple[dict[str, str], dict[str, str]]:
    """Separate source-reported methods from numeric estimates and review flags."""
    props = product.get("properties")
    if not isinstance(props, dict):
        props = {}
    values = {}
    states = {}
    for name in METHOD_FIELDS:
        if name not in props:
            states[name] = "ABSENT"
        elif props[name] is None:
            states[name] = "NULL"
        else:
            candidate = _field_value(props[name])
            if candidate is None or not candidate.strip() or len(str(props[name])) > 90:
                states[name] = "UNSUPPORTED_TYPE"
            else:
                states[name] = "PRESENT"
                values[name] = candidate
    return values, states


def _magnitude_method(version: dict) -> tuple[str | None, str]:
    seen = {version["reported_method_fields"][key].strip().lower()
            for key in MAGNITUDE_METHOD_FIELDS
            if version["reported_method_field_states"][key] == "PRESENT"}
    if len(seen) > 1:
        return None, "AMBIGUOUS_ALIASES"
    if len(seen) == 1:
        return next(iter(seen)), "REPORTED"
    return None, "UNREPORTED"


def _scientific_scalar(value: str, field: str) -> float | datetime | None:
    """Interpret only documented numeric/time fields; text changes are not measures."""
    if field in SCIENTIFIC_NUMERIC_FIELDS:
        try:
            number = float(value)
        except (TypeError, ValueError, OverflowError):
            return None
        if not math.isfinite(number):
            return None
        if field == "latitude" and not -90 <= number <= 90:
            return None
        if field == "longitude" and not -180 <= number <= 180:
            return None
        return number
    if field in SCIENTIFIC_TIME_FIELDS:
        try:
            instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except (TypeError, ValueError, OverflowError):
            return None
        if instant.tzinfo is None:
            return None
        return instant.astimezone(timezone.utc)
    return None


def _method_and_estimate_audit(older: dict, newer: dict,
                               changed_fields: list[dict]) -> dict:
    """Add stricter V4 conclusions without rewriting historical V1–V3 bytes.

    Numeric formatting and value availability are not scientific changes;
    a magnitude in another measurement method cannot be directly differenced.
    """
    methods = []
    for field in METHOD_FIELDS:
        before_state = older["reported_method_field_states"][field]
        after_state = newer["reported_method_field_states"][field]
        before = older["reported_method_fields"].get(field)
        after = newer["reported_method_fields"].get(field)
        if before_state != after_state or before != after:
            methods.append({"field": field, "before": before, "after": after,
                            "before_state": before_state, "after_state": after_state})
    earlier_method, before_status = _magnitude_method(older)
    newer_method, after_status = _magnitude_method(newer)
    if "AMBIGUOUS_ALIASES" in (before_status, after_status):
        relation = "AMBIGUOUS_REPORTED_METHOD"
    elif earlier_method is None or newer_method is None:
        relation = "METHOD_NOT_ESTABLISHED"
    elif earlier_method == newer_method:
        relation = "SAME_REPORTED_METHOD"
    else:
        relation = "CHANGED_REPORTED_METHOD"
    valid, blocked, format_only = [], [], []
    for change in changed_fields:
        field = change["field"]
        if field not in SCIENTIFIC_NUMERIC_FIELDS | SCIENTIFIC_TIME_FIELDS:
            continue
        if older["status"] in DELETED_STATUSES or newer["status"] in DELETED_STATUSES:
            reason = "DELETED_PRODUCT_VERSION"
        elif any(field in version.get("display_truncated_fields", []) for version in (older, newer)):
            reason = "DISPLAY_TRUNCATED_SOURCE_VALUE"
        elif (older["reported_field_states"][field] != "PRESENT"
              or newer["reported_field_states"][field] != "PRESENT"):
            reason = "MISSING_OR_UNSUPPORTED_VALUE"
        else:
            before = _scientific_scalar(change["before"], field)
            after = _scientific_scalar(change["after"], field)
            if before is None or after is None:
                reason = "INVALID_OR_UNPARSABLE_ESTIMATE"
            elif before == after:
                format_only.append(change)
                continue
            elif field == "magnitude" and relation != "SAME_REPORTED_METHOD":
                reason = "MAGNITUDE_METHOD_" + relation
            else:
                valid.append(change)
                continue
        blocked.append({**change, "why_not_comparable": reason})
    return {
        "reported_measurement_method_changes": methods,
        "reported_magnitude_method_comparison": {
            "before": earlier_method, "after": newer_method,
            "before_source_state": before_status, "after_source_state": after_status,
            "relation": relation,
            "note": "Source-declared magnitude methods; equivalence is not established for different or missing methods."},
        "reported_qualified_estimate_value_changes": valid,
        "reported_blocked_estimate_value_changes": blocked,
        "reported_estimate_format_only_changes": format_only,
    }


def _reported_coordinate_shift(older: dict, newer: dict, product_type: str,
                               coordinate_model: str = "auto") -> dict | None:
    """Descriptive source-product point estimates; not earthquake relocation.

    No covariance, location confidence region or statistical test accompanies
    these paired product fields, so significance must never be inferred.
    """
    if product_type != "origin":
        return None
    if any(version["status"] in DELETED_STATUSES for version in (older, newer)):
        return None
    values = []
    for version in (older, newer):
        if any(field in version.get("display_truncated_fields", []) for field in ("latitude", "longitude")):
            return None
        props = version["reported_properties"]
        try:
            lat = float(props["latitude"])
            lon = float(props["longitude"])
        except (KeyError, TypeError, ValueError, OverflowError):
            return None
        if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
            return None
        values.append((lat, lon))
    if coordinate_model == "spherical":
        distance = great_circle_km(*values[0], *values[1])
        method = "spherical Haversine fallback"
    else:
        distance, method = geographic_distance(*values[0], *values[1])
    return {"reported_surface_separation_km": round(distance, 4),
            "distance_model": method,
            "interpretation": "Separation between two source-reported origin point estimates; not physical movement or statistically significant relocation.",
            "uncertainty_model_available": False}


def parse_comcat_archive(raw: bytes, source_url: str, captured_at: str,
                         provenance: str = "official-api", *, coordinate_model: str = "auto") -> dict:
    if coordinate_model not in {"auto", "spherical"}:
        raise EvidenceError("Unsupported coordinate-distance model")
    if not raw or len(raw) > MAX_COMCAT_BYTES:
        raise EvidenceError("ComCat source must be a nonempty GeoJSON response at most 5 MB")
    try:
        doc = json.loads(raw, parse_constant=lambda _: (_ for _ in ()).throw(ValueError("Nonfinite value")))
    except (UnicodeError, ValueError) as exc:
        raise EvidenceError("ComCat response is not strict JSON") from exc
    if not isinstance(doc, dict) or doc.get("type") != "Feature":
        raise EvidenceError("ComCat response must be one GeoJSON Feature")
    event_id = doc.get("id")
    if not isinstance(event_id, str) or not KEY_PATTERN.fullmatch(event_id):
        raise EvidenceError("ComCat response has an invalid event ID")
    if source_url not in {official_query(event_id), official_query(event_id, include_deleted=True)}:
        raise EvidenceError("ComCat response does not match its exact official query URL")
    event = doc.get("properties")
    if not isinstance(event, dict) or not isinstance(event.get("products"), dict):
        raise EvidenceError("ComCat response does not include a products dictionary")
    products = event["products"]
    chains: dict[tuple[str, str, str], list[dict]] = {}
    # Exact same-key repeats are allowed, but *conflicting* repeats are
    # ambiguous: silently keeping the first would fabricate a unique history.
    seen_version_hashes: dict[tuple[str, str, str, int], str] = {}
    total_objects = 0
    duplicates = 0
    deleted = 0
    for product_type, values in products.items():
        if not isinstance(product_type, str) or not isinstance(values, list):
            continue
        for ordinal, item in enumerate(values):
            total_objects += 1
            if total_objects > MAX_PRODUCT_OBJECTS:
                raise EvidenceError("ComCat response contains more product objects than this bounded prototype supports")
            if not isinstance(item, dict):
                continue
            source, code, updated = item.get("source"), item.get("code"), item.get("updateTime")
            if not isinstance(source, str) or not isinstance(code, str):
                continue
            if not (0 < len(source) <= 90 and 0 < len(code) <= 140 and 0 < len(product_type) <= 90):
                continue
            try:
                utc = _clock(updated)
            except EvidenceError:
                continue
            version_key = (source, product_type, code, updated)
            normalized_object_sha256 = hashlib.sha256(json.dumps(
                item, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                allow_nan=False).encode("utf-8")).hexdigest()
            if version_key in seen_version_hashes:
                if seen_version_hashes[version_key] != normalized_object_sha256:
                    raise EvidenceError("Conflicting ComCat objects share source/type/code/updateTime; history is ambiguous")
                duplicates += 1
                continue
            seen_version_hashes[version_key] = normalized_object_sha256
            status = str(item.get("status") or "UNKNOWN").upper()[:30]
            deleted += int(status in DELETED_STATUSES)
            method_fields, method_states = _reported_method_view(item)
            weight = item.get("preferredWeight")
            if isinstance(weight, bool) or not isinstance(weight, (float, int)) or not math.isfinite(weight):
                weight = None
            chains.setdefault((source, product_type, code), []).append({
                "source": source, "type": product_type, "code": code,
                # RFC 6901 JSON Pointer into the exact retained source body.
                "source_json_pointer": "/properties/products/" + product_type.replace("~", "~0").replace("/", "~1") + f"/{ordinal}",
                "update_time": utc, "update_millis": updated, "status": status,
                "preferred_weight_reported": weight, "reported_properties": _fields(item),
                "reported_field_states": _field_states(item),
                "display_truncated_fields": [field for field in FOCUS_FIELDS
                    if isinstance(item.get("properties"), dict)
                    and isinstance(item["properties"].get(field), str)
                    and len(item["properties"][field]) > 90],
                "reported_method_fields": method_fields,
                "reported_method_field_states": method_states,
                "product_object_sha256": normalized_object_sha256,
            })

    result_chains = []
    historical_chains = 0
    historical_versions = 0
    property_transitions = 0
    for key, versions in sorted(chains.items(), key=lambda kv: (kv[0][1], kv[0][0], kv[0][2])):
        versions.sort(key=lambda p: p["update_millis"])
        is_history = len(versions) > 1
        historical_chains += int(is_history)
        historical_versions += len(versions) - 1 if is_history else 0
        transitions = []
        for older, newer in zip(versions, versions[1:]):
            names = sorted(set(older["reported_properties"]) | set(newer["reported_properties"]))
            changed_fields = [{"field": field,
                               "before": older["reported_properties"].get(field),
                               "after": newer["reported_properties"].get(field)}
                              for field in names
                              if older["reported_properties"].get(field) != newer["reported_properties"].get(field)]
            availability_changes = [{"field": field,
                                     "before_state": older["reported_field_states"][field],
                                     "after_state": newer["reported_field_states"][field]}
                                    for field in FOCUS_FIELDS
                                    if older["reported_field_states"][field] != newer["reported_field_states"][field]]
            measured_changes = [field for field in changed_fields
                                if older["reported_field_states"][field["field"]] == "PRESENT"
                                and newer["reported_field_states"][field["field"]] == "PRESENT"
                                and older["status"] not in DELETED_STATUSES
                                and newer["status"] not in DELETED_STATUSES]
            property_transitions += bool(changed_fields)
            transitions.append({"earlier": older["update_time"], "later": newer["update_time"],
                                "reported_property_changes": changed_fields,
                                "reported_measured_value_changes": measured_changes,
                                "reported_field_availability_changes": availability_changes,
                                **_method_and_estimate_audit(older, newer, changed_fields),
                                "status_transition": {"from": older["status"], "to": newer["status"],
                                                      "changed": older["status"] != newer["status"],
                                                      "deleted_version_involved": older["status"] in DELETED_STATUSES
                                                      or newer["status"] in DELETED_STATUSES},
                                "content_bytes_compared": False,
                                "reported_origin_separation": _reported_coordinate_shift(older, newer, key[1], coordinate_model)})
        result_chains.append({"source": key[0], "type": key[1], "code": key[2],
                              "genuine_product_version_chain": is_history,
                              "versions": versions, "adjacent_transitions": transitions})

    # A 5 MB response has a bounded object count, but the dashboard only needs
    # the historical chains + a small context sample; no silent truncation.
    # Put source estimation evidence first; product counts alone should not
    # privilege a frequently updated impact/rendering product over an origin.
    focus_order = {"origin": 0, "phase-data": 1, "moment-tensor": 2,
                   "internal-moment-tensor": 3, "shakemap": 4}
    result_chains.sort(key=lambda c: (-int(c["genuine_product_version_chain"]),
                                      focus_order.get(c["type"], 10),
                                      -len(c["versions"]), c["type"], c["source"], c["code"]))
    shown = result_chains[:MAX_CHAINS_SHOWN]
    return {
        "schema": "rivraq-comcat-product-history-v1", "event_id": event_id,
        "place": str(event.get("place") or "Location not supplied")[:180],
        "captured_at": captured_at, "provenance": provenance, "source_url": source_url,
        "raw_sha256": hashlib.sha256(raw).hexdigest(), "raw_byte_count": len(raw),
        "total_product_objects": total_objects,
        "distinct_product_versions": len(seen_version_hashes),
        "distinct_product_chains": len(result_chains),
        "genuine_version_chains": historical_chains,
        "superseded_product_versions": historical_versions,
        "deleted_product_versions": deleted,
        "reported_property_change_transitions": property_transitions,
        "duplicate_version_objects": duplicates,
        "chains_shown": len(shown), "chains_omitted": max(0, len(result_chains) - len(shown)),
        "chains": shown,
        "claim_gates": {
            "previous_product_versions_present": historical_chains > 0,
            "old_whole_event_snapshots_reconstructed": False,
            "individual_product_content_downloaded": False,
            "upstream_signed_attestation_verified": False,
        },
        "limitations": [
            "Versions share source, product type and code; a different product type is not an older version.",
            "The included superseded/deleted product objects are not reconstructed prior whole-event GeoJSON responses.",
            "Only selected public product-property values were compared; referenced file contents were not downloaded.",
            "A publisher product update time differs from this computer's acquisition clock.",
            "The local SHA-256 and optional local signature do not authenticate an upstream USGS signature.",
        ],
    }
