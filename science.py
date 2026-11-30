"""Bounded scientific interpretation of USGS GeoJSON event snapshots.

No earthquake prediction, loss calculation, hazard alert or attribution of
source-origin signatures is attempted. WGS84 is used only when GeographicLib
is installed; its absence triggers a *labelled* spherical fallback.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
import re
from typing import Any

try:
    from geographiclib.geodesic import Geodesic
except ImportError:  # Existing installations run honestly until deps update.
    Geodesic = None


MEAN_EARTH_RADIUS_KM = 6371.0088  # IUGG mean radius, *spherical* model
MAX_RAW_BYTES = 1_000_000


class EvidenceError(ValueError):
    """A malformed or scientifically insufficient evidence record."""


def _finite(value: Any, name: str, *, optional: bool = False) -> float | None:
    if optional and value is None:
        return None
    if isinstance(value, bool):
        raise EvidenceError(f"{name} must be numeric, not boolean")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise EvidenceError(f"{name} must be a finite number") from exc
    if not math.isfinite(result):
        raise EvidenceError(f"{name} must be finite")
    return result


def _time_utc(millis: Any, field: str) -> str:
    if isinstance(millis, bool) or not isinstance(millis, int) or millis <= 0:
        raise EvidenceError(f"{field} must be positive integer epoch milliseconds")
    try:
        return datetime.fromtimestamp(millis / 1000, tz=timezone.utc).isoformat().replace("+00:00", "Z")
    except (ValueError, OSError, OverflowError) as exc:
        raise EvidenceError(f"{field} is out of datetime range") from exc


def _observation_context(props: dict[str, Any]) -> dict[str, Any]:
    """Source-declared location metadata; never a normalized quality score.

    USGS `dmin` is in angular degrees, `gap` in angular degrees and `rms`
    is a travel-time residual in seconds. None establishes a confidence bound.
    """
    station_count = props.get("nst")
    if station_count is not None:
        if isinstance(station_count, bool) or not isinstance(station_count, int) or not 0 <= station_count <= 1_000_000:
            raise EvidenceError("nst must be a non-negative integer station count")
    magnitude_station_count = props.get("magNst")
    if magnitude_station_count is not None:
        if (isinstance(magnitude_station_count, bool) or not isinstance(magnitude_station_count, int)
                or not 0 <= magnitude_station_count <= 1_000_000):
            raise EvidenceError("magNst must be a non-negative integer station count")
    gap = _finite(props.get("gap"), "Azimuthal gap", optional=True)
    if gap is not None and not 0 <= gap <= 360:
        raise EvidenceError("Azimuthal gap must be 0–360 degrees")
    dmin = _finite(props.get("dmin"), "Nearest station distance", optional=True)
    rms = _finite(props.get("rms"), "Travel-time residual RMS", optional=True)
    if dmin is not None and dmin < 0:
        raise EvidenceError("Nearest station angular distance cannot be negative")
    if rms is not None and rms < 0:
        raise EvidenceError("Travel-time residual RMS cannot be negative")
    return {
        "station_count": station_count,
        "magnitude_station_count": magnitude_station_count,
        "azimuthal_gap_deg": gap,
        "nearest_station_distance_deg": dmin,
        "travel_time_residual_rms_s": rms,
        "interpretation": "Publisher-reported geometry and residuals; not a calibrated uncertainty interval or accuracy score.",
    }


def _product_provenance(props: dict[str, Any]) -> list[dict[str, Any]]:
    """Describe listed ComCat product objects without inventing revisions.

    Product identity is (source, type, code, updateTime). Product records in
    one saved event response are not automatically historical *event views*.
    """
    grouped = props.get("products")
    if not isinstance(grouped, dict):
        return []
    records: list[dict[str, Any]] = []
    for kind, products in sorted(grouped.items()):
        if not isinstance(kind, str) or not isinstance(products, list):
            continue
        for product in products:
            if len(records) >= 48:
                return records
            if not isinstance(product, dict):
                continue
            source, code, updated = product.get("source"), product.get("code"), product.get("updateTime")
            if not isinstance(source, str) or not isinstance(code, str):
                continue
            if isinstance(updated, bool) or not isinstance(updated, int) or updated <= 0:
                continue
            try:
                clock = _time_utc(updated, "ComCat product update")
            except EvidenceError:
                continue
            records.append({"type": kind[:60], "source": source[:60], "code": code[:100],
                            "updated": clock})
    return records


@dataclass(frozen=True)
class Snapshot:
    raw: bytes
    source_url: str
    captured_at: str
    provenance: str  # 'synthetic', 'official-api', 'official-curated' or 'user-provided'


def parse_event(snapshot: Snapshot) -> dict[str, Any]:
    if not snapshot.raw or len(snapshot.raw) > MAX_RAW_BYTES:
        raise EvidenceError("Source response must be 1–1,000,000 bytes")
    try:
        data = json.loads(snapshot.raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvidenceError("Input is not valid UTF-8 GeoJSON") from exc
    if not isinstance(data, dict) or data.get("type") != "Feature":
        raise EvidenceError("USGS event must be a GeoJSON Feature")
    event_id = data.get("id")
    props = data.get("properties")
    geom = data.get("geometry")
    # Shared contract with the local export/receipt paths. A source ID that
    # cannot be exported safely must not be accepted as an importable event.
    if not isinstance(event_id, str) or re.fullmatch(r"[A-Za-z0-9_-]{3,48}", event_id) is None:
        raise EvidenceError("Event ID is missing or malformed")
    if not isinstance(props, dict) or not isinstance(geom, dict) or geom.get("type") != "Point":
        raise EvidenceError("GeoJSON needs properties and Point geometry")
    coords = geom.get("coordinates")
    if not isinstance(coords, list) or len(coords) < 3:
        raise EvidenceError("Point must contain longitude, latitude and depth")
    longitude = _finite(coords[0], "Longitude")
    latitude = _finite(coords[1], "Latitude")
    depth_km = _finite(coords[2], "Depth", optional=True)
    if not -180 <= longitude <= 180 or not -90 <= latitude <= 90:
        raise EvidenceError("Latitude/longitude outside valid geographic range")
    magnitude = _finite(props.get("mag"), "Magnitude", optional=True)
    # Deliberately reject extreme/likely corrupted numbers; a calibrated range
    # is not a claim about the physical theoretical maximum of magnitude.
    if magnitude is not None and not -5 <= magnitude <= 15:
        raise EvidenceError("Magnitude outside prototype's cautious -5…15 validation range")
    horizontal_error = _finite(props.get("horizontalError"), "Horizontal error", optional=True)
    depth_error = _finite(props.get("depthError"), "Depth error", optional=True)
    magnitude_error = _finite(props.get("magError"), "Magnitude error", optional=True)
    if horizontal_error is not None and horizontal_error < 0:
        raise EvidenceError("Horizontal error cannot be negative")
    if depth_error is not None and depth_error < 0:
        raise EvidenceError("Depth error cannot be negative")
    if magnitude_error is not None and magnitude_error < 0:
        raise EvidenceError("Magnitude error cannot be negative")
    mag_type = props.get("magType") if isinstance(props.get("magType"), str) else None
    if mag_type is not None:
        mag_type = mag_type[:48] or None

    def source_label(field: str) -> str | None:
        value = props.get(field)
        if not isinstance(value, str):
            return None
        return value.strip()[:80] or None

    warnings = []
    if magnitude is None:
        warnings.append("Magnitude is missing; magnitude/energy comparisons are withheld.")
    if depth_km is None:
        warnings.append("Depth is missing; depth comparison is withheld.")
    if horizontal_error is None:
        warnings.append("Publisher horizontal uncertainty was not supplied; displacement significance is unknown.")
    if depth_error is None:
        warnings.append("Publisher depth uncertainty was not supplied; depth-change significance is unknown.")
    if magnitude_error is None:
        warnings.append("Publisher magnitude error is not supplied; do not manufacture a magnitude confidence interval.")
    if snapshot.provenance != "official-api":
        warnings.append("Origin was not independently fetched by this app; upstream authenticity is unverified.")
    if snapshot.provenance == "official-curated":
        warnings.append("Authentic USGS-source bytes captured during development, but HTTP provenance is not cryptographically attested; inspect URL and raw hash.")
    if snapshot.provenance == "synthetic":
        warnings.append("SYNTHETIC RESEARCH FIXTURE: not an actual USGS earthquake or source revision.")
    observations = _observation_context(props)
    products = _product_provenance(props)
    return {
        "id": event_id,
        "place": str(props.get("place") or "Location not specified")[:150],
        "magnitude": magnitude,
        "mag_type": mag_type,
        "latitude": latitude,
        "longitude": longitude,
        "depth_km": depth_km,
        "horizontal_error_km": horizontal_error,
        "depth_error_km": depth_error,
        "magnitude_error": magnitude_error,
        "location_source": source_label("locationSource"),
        "magnitude_source": source_label("magSource"),
        "network": source_label("net"),
        "event_time": _time_utc(props.get("time"), "Event time"),
        "source_updated": _time_utc(props.get("updated"), "Updated time"),
        "review_status": str(props.get("status") or "unknown")[:50],
        "source_url": snapshot.source_url,
        "provenance": snapshot.provenance,
        "captured_at": snapshot.captured_at,
        "raw_sha256": hashlib.sha256(snapshot.raw).hexdigest(),
        "raw_byte_count": len(snapshot.raw),
        "observation_context": observations,
        "product_provenance": products,
        "warnings": warnings,
    }


def great_circle_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Numerically stable haversine over a mean-radius sphere, not WGS84 geodesic."""
    for lat, lon in [(lat1, lon1), (lat2, lon2)]:
        if not -90 <= lat <= 90 or not -180 <= lon <= 180:
            raise EvidenceError("Invalid coordinates")
    a1, a2 = math.radians(lat1), math.radians(lat2)
    delta_lat = a2 - a1
    delta_lon = math.radians(lon2 - lon1)
    a = math.sin(delta_lat / 2) ** 2 + math.cos(a1) * math.cos(a2) * math.sin(delta_lon / 2) ** 2
    return 2 * MEAN_EARTH_RADIUS_KM * math.asin(math.sqrt(min(1.0, max(0.0, a))))


def geographic_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> tuple[float, str]:
    """Real WGS84 inverse geodesic (Karney), with an explicitly labelled fallback."""
    for lat, lon in ((lat1, lon1), (lat2, lon2)):
        if not math.isfinite(lat) or not math.isfinite(lon) or not -90 <= lat <= 90 or not -180 <= lon <= 180:
            raise EvidenceError("Invalid coordinates for inverse geodesic")
    if Geodesic is not None:
        return Geodesic.WGS84.Inverse(lat1, lon1, lat2, lon2)["s12"] / 1000, "WGS84 Karney inverse"
    return great_circle_km(lat1, lon1, lat2, lon2), "spherical Haversine fallback"


def compare_snapshots(first: dict[str, Any], second: dict[str, Any]) -> dict[str, Any]:
    if first["id"] != second["id"]:
        raise EvidenceError("Cannot call two different event IDs revisions of the same event")
    fields = ("magnitude", "mag_type", "latitude", "longitude", "depth_km", "review_status", "source_updated")
    changes = [
        {"field": field, "before": first[field], "after": second[field]}
        for field in fields if first[field] != second[field]
    ]
    distance = great_circle_km(first["latitude"], first["longitude"], second["latitude"], second["longitude"])
    geodesic_distance, distance_model = geographic_distance(
        first["latitude"], first["longitude"], second["latitude"], second["longitude"])
    if first["magnitude"] is None or second["magnitude"] is None:
        delta_magnitude = None
    else:
        delta_magnitude = second["magnitude"] - first["magnitude"]
    # The empirical energy ratio is conditionally meaningful for two Mw values,
    # NOT a ratio of ground shaking, casualties, risk or absolute seismic energy.
    # USGS magType mww denotes moment magnitude from W-phase inversion.
    # Only IDENTICAL recognised moment-magnitude types are compared.
    moment_types = {"mw", "mww", "mwc", "mwb", "mwr", "mwp"}
    comparable_mw = first["mag_type"] == second["mag_type"] and first["mag_type"] in moment_types
    energy_ratio = 10 ** (1.5 * delta_magnitude) if comparable_mw and delta_magnitude is not None else None
    delta_depth = (
        second["depth_km"] - first["depth_km"]
        if first["depth_km"] is not None and second["depth_km"] is not None else None
    )
    flags = []
    if second["source_updated"] <= first["source_updated"]:
        flags.append("Source update timestamps do not increase; acquisition order is not proof of revision order.")
    if first["provenance"] != second["provenance"]:
        flags.append("Snapshots have different acquisition provenance; cross-source interpretation requires review.")
    if energy_ratio is None:
        flags.append("Energy ratio withheld: both magnitudes must be non-null and use the same recognized moment-magnitude type (Mw family).")
    flags.append(f"Surface displacement method: {distance_model}; geometric separation is not a confidence interval.")
    flags.append("Even with horizontalError, relocation significance cannot be inferred from point distance alone.")
    return {
        "event_id": first["id"],
        "changes": changes,
        "changed_fields": len(changes),
        "magnitude_delta": delta_magnitude,
        "approx_energy_ratio": energy_ratio,
        "depth_delta_km": delta_depth,
        "spherical_surface_displacement_km": distance,
        "surface_displacement_km": geodesic_distance,
        "distance_model": distance_model,
        "source_uncertainty_km": [first["horizontal_error_km"], second["horizontal_error_km"]],
        "flags": flags,
        "scientific_contract": "Observed revision comparison only; no hazard or decision-grade impact inference",
    }


def make_fixture() -> list[Snapshot]:
    """A clearly synthetic two-version event for offline-first end-to-end QA."""
    base = {
        "type": "Feature", "id": "RIVRAQ-SYNTHETIC-001",
        "geometry": {"type": "Point", "coordinates": [119.271, 36.083, 12.0]},
        "properties": {"mag": 5.6, "magType": "mw", "place": "Illustrative research region (NOT A REAL EVENT)",
                       "time": 1741594440000, "updated": 1741594440000,
                       "horizontalError": 1.2, "depthError": 2.0, "status": "automatic"},
    }
    later = json.loads(json.dumps(base))
    later["geometry"]["coordinates"] = [119.268, 36.087, 13.5]
    later["properties"].update({"mag": 5.8, "updated": 1741610160000, "status": "reviewed", "horizontalError": 0.8})
    snapshots = []
    for i, data in enumerate((base, later)):
        raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        snapshots.append(Snapshot(
            raw=raw, source_url="synthetic://rivraq/research-fixture",
            captured_at=f"2025-03-1{0 + i}T13:00:00Z", provenance="synthetic"
        ))
    return snapshots


def report_for(snapshots: list[Snapshot]) -> dict[str, Any]:
    if not 1 <= len(snapshots) <= 8:
        raise EvidenceError("Prototype accepts 1–8 snapshots of a single event")
    parsed = [parse_event(snapshot) for snapshot in snapshots]
    if len({item["id"] for item in parsed}) != 1:
        raise EvidenceError("A history must contain only one stable event ID")
    comparison = compare_snapshots(parsed[0], parsed[-1]) if len(parsed) > 1 else None
    synthetic = all(item["provenance"] == "synthetic" for item in parsed)
    source_observed = (
        comparison is not None
        and comparison["changed_fields"] > 0
        and all(item["provenance"] == "official-api" for item in parsed)
        and len({item["source_url"] for item in parsed}) == 1
        and parsed[-1]["source_updated"] > parsed[0]["source_updated"]
    )
    energy_supported = comparison is not None and comparison["approx_energy_ratio"] is not None
    # Claim admissibility is a set of transparent boolean prerequisites, not a
    # subjective 0–100 confidence score. Unknown upstream provenance and
    # missing uncertainty models are never silently promoted to 'verified'.
    claims = {
        "real_source_revision_observed": {
            "admissible": source_observed,
            "reason": "At least two different, correctly ordered official-API source captures are required; a single capture or simulation cannot show real publisher history."
        },
        "approximate_energy_ratio": {
            "admissible": energy_supported,
            "reason": "Requires two non-null magnitudes with exactly the same recognized moment-magnitude type; describes an approximation to estimates, not a physical change."
        },
        "statistically_significant_relocation": {
            "admissible": False,
            "reason": "Withheld: an independently validated uncertainty/covariance model is not implemented; geometric distance alone proves no significance."
        },
        "cryptographically_authenticated_upstream": {
            "admissible": False,
            "reason": "Withheld: no USGS publisher signature or independently authenticated attestation is included; a local RIVRAQ signature cannot substitute."
        },
    }
    # v2 is additive. The legacy capsule-v1 comparison and gate byte contract
    # stays unchanged so independently saved historical packages still verify.
    from rivraq.scientific_core_v2 import scientific_core_v2
    from rivraq.scientific_core_v3 import scientific_core_v3
    return {
        "event_id": parsed[0]["id"],
        "synthetic": synthetic,
        "snapshots": parsed,
        "comparison": comparison,
        "scientific_core_v2": scientific_core_v2(snapshots, parsed),
        "scientific_core_v3": scientific_core_v3(snapshots, parsed),
        "claim_admissibility": claims,
        "limitations": [
            "This is a captured-evidence history, not an exhaustive publisher revision archive.",
            "A signed package authenticates its signer under a separately trusted key, not the upstream data publisher.",
            "No earthquake early warning, risk or safety advice is supplied.",
        ],
    }
