"""Traceable, descriptive audit of an archived USGS GeoJSON feature collection.

This is a single captured feed, NOT a population estimator or inferential study.
"""

from __future__ import annotations

from collections import Counter
import hashlib
import json
import math
import re
from typing import Any

from rivraq.science import EvidenceError


FIELDS = ("mag", "magType", "time", "updated", "horizontalError", "depthError", "status")
CATALOG_ID = re.compile(r"^[A-Za-z0-9_-]{3,60}$")
MAGNITUDE_BANDS = ((4.5, 5.0, "4.5–4.9"), (5.0, 5.5, "5.0–5.4"),
                   (5.5, 6.0, "5.5–5.9"), (6.0, 6.5, "6.0–6.4"),
                   (6.5, float("inf"), "6.5+"))


def _numeric(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    return float(value)


def audit_feed(raw: bytes, source_url: str, capture_description: str) -> dict[str, Any]:
    if not raw or len(raw) > 2_000_000:
        raise EvidenceError("Audit feed must be 1–2,000,000 bytes")
    try:
        doc = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvidenceError("Feed isn't valid JSON") from exc
    if not isinstance(doc, dict) or doc.get("type") != "FeatureCollection":
        raise EvidenceError("Audit requires a GeoJSON FeatureCollection, not a single event")
    features = doc.get("features")
    if not isinstance(features, list) or not features or len(features) > 10_000:
        raise EvidenceError("Feed's features array is invalid or too large")
    records = []
    ids = []
    for feature in features:
        if not isinstance(feature, dict) or not isinstance(feature.get("properties"), dict):
            raise EvidenceError("Invalid feature properties in feed")
        event_id = feature.get("id")
        if not isinstance(event_id, str) or not event_id:
            raise EvidenceError("Unidentified feature in feed")
        ids.append(event_id)
        records.append(feature["properties"])

    count = len(records)
    missing = {field: sum(row.get(field) is None for row in records) for field in FIELDS}
    types = Counter(str(row.get("magType") or "UNKNOWN") for row in records)
    statuses = Counter(str(row.get("status") or "UNKNOWN") for row in records)
    magnitudes = [value for row in records if (value := _numeric(row.get("mag"))) is not None]
    band_counts = {label: sum(lower <= mag < upper for mag in magnitudes)
                   for lower, upper, label in MAGNITUDE_BANDS}
    below_band = sum(mag < 4.5 for mag in magnitudes)
    # The 4.5+ feed may include events subsequently revised below its nominal
    # threshold. Keep such observations explicit instead of discarding them.
    if below_band:
        band_counts = {"Below 4.5 (revised)": below_band, **band_counts}
    depths = []
    valid_geo_point_rows = 0
    invalid_geo_point_rows = 0
    for feature in features:
        geometry = feature.get("geometry")
        coordinates = geometry.get("coordinates") if isinstance(geometry, dict) and geometry.get("type") == "Point" else None
        if isinstance(coordinates, list) and len(coordinates) >= 2:
            lon, lat = (_numeric(value) for value in coordinates[:2])
            depth = _numeric(coordinates[2]) if len(coordinates) >= 3 else None
            if lon is not None and lat is not None and -180 <= lon <= 180 and -90 <= lat <= 90:
                valid_geo_point_rows += 1
                if depth is not None:
                    depths.append(depth)
                continue
        invalid_geo_point_rows += 1
    depth_bands = {
        "Shallow <70 km": sum(depth < 70 for depth in depths),
        "Intermediate 70–300 km": sum(70 <= depth < 300 for depth in depths),
        "Deep ≥300 km": sum(depth >= 300 for depth in depths),
    }
    event_times = [row["time"] for row in records if _numeric(row.get("time")) is not None]
    valid_time_pairs = [(start, end) for row in records
                        if (start := _numeric(row.get("time"))) is not None
                        and (end := _numeric(row.get("updated"))) is not None]
    inverted_time_pairs = sum(updated < event for event, updated in valid_time_pairs)
    return {
        "scope": "single-archived-rolling-week-feed; descriptive only, no population inference",
        "source_url": source_url,
        "capture_description": capture_description,
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
        "events": count,
        "unique_event_ids": len(set(ids)),
        "duplicate_event_id_occurrences": count - len(set(ids)),
        "valid_geo_point_rows": valid_geo_point_rows,
        "invalid_geo_point_rows": invalid_geo_point_rows,
        "valid_event_and_update_time_pairs": len(valid_time_pairs),
        "updated_before_event_time_rows": inverted_time_pairs,
        "missing_count_by_property": missing,
        "missing_percent_by_property": {field: round(100 * total / count, 2) for field, total in missing.items()},
        "magnitude_type_count": dict(sorted(types.items())),
        "status_count": dict(sorted(statuses.items())),
        "min_magnitude": min(magnitudes) if magnitudes else None,
        "max_magnitude": max(magnitudes) if magnitudes else None,
        "magnitude_band_count": band_counts,
        "magnitude_band_observed": len(magnitudes),
        "depth_band_count": depth_bands,
        "depth_observed": len(depths),
        "event_time_range_utc_ms": [min(event_times), max(event_times)] if event_times else None,
        "warning": "This is one selected USGS 4.5+ week feed. 100% missingness in this CAPTURE is not proof of global 100% missingness. Missing ≠ zero uncertainty. Timestamp ordering only checks reported values, not independently certified chronology.",
    }


def catalog_feed(raw: bytes, source_url: str, capture_description: str) -> dict[str, Any]:
    """A bounded, source-linked *summary* catalog, never a detailed event trail.

    One archived GeoJSON summary is our only input. Do not silently turn it
    into live USGS history, independent revisions or a complete event catalog.
    """
    quality = audit_feed(raw, source_url, capture_description)
    doc = json.loads(raw)
    events = []
    for feature in doc["features"]:
        event_id = feature["id"]
        props = feature["properties"]
        geo = feature.get("geometry")
        coords = geo.get("coordinates") if isinstance(geo, dict) and geo.get("type") == "Point" else None
        if not isinstance(coords, list) or len(coords) < 2 or not CATALOG_ID.fullmatch(event_id):
            continue
        longitude, latitude = (_numeric(value) for value in coords[:2])
        depth = _numeric(coords[2]) if len(coords) >= 3 else None
        if longitude is None or latitude is None or not (-180 <= longitude <= 180 and -90 <= latitude <= 90):
            continue
        event_time = _numeric(props.get("time"))
        magnitude = _numeric(props.get("mag"))
        place = props.get("place")
        method = props.get("magType")
        events.append({
            "id": event_id,
            "place": place[:180] if isinstance(place, str) and place.strip() else "Place not specified",
            "longitude": longitude,
            "latitude": latitude,
            "depth_km": depth,
            "magnitude": magnitude,
            "mag_type": method[:24] if isinstance(method, str) and method else "UNKNOWN",
            "time_utc_ms": int(event_time) if event_time is not None else None,
            "source_url": "https://earthquake.usgs.gov/earthquakes/eventpage/" + event_id,
        })
    events.sort(key=lambda event: (event["time_utc_ms"] is not None, event["time_utc_ms"] or 0), reverse=True)
    return {
        "scope": "archived USGS M4.5+ rolling-week SUMMARY only; no inference of global coverage or revisions",
        "source_url": source_url,
        "capture_description": capture_description,
        "raw_sha256": quality["raw_sha256"],
        "source_rows": quality["events"],
        "mapped_rows": len(events),
        "excluded_rows": quality["events"] - len(events),
        "events": events,
    }
