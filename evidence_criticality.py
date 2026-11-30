"""Bounded leave-one-evidence-out sensitivity tests for a selected ComCat claim.

Only transient copies are mutated. The saved source bytes and signed passports
are never changed. This is *not* a causal intervention, validity benchmark,
publisher correction or independently obtained historical response.
"""

from __future__ import annotations

import copy
import hashlib
import json

from rivraq.claim_passport import make_passport
from rivraq.science import EvidenceError


SCHEMA = "rivraq-critical-evidence-inspector-v1"
TARGET_CLAIMS = ("same_product_revision", "tracked_property_revision", "origin_estimate_revision")
FIELD_ORDER = ("magnitude", "latitude", "longitude", "depth", "eventtime")


def _pointer_parts(pointer: str) -> list[str]:
    if not isinstance(pointer, str) or not pointer.startswith("/properties/products/"):
        raise EvidenceError("Product pointer does not address a retained source product")
    return [part.replace("~1", "/").replace("~0", "~") for part in pointer.split("/")[1:]]


def _product(document: dict, pointer: str) -> dict:
    parts = _pointer_parts(pointer)
    if len(parts) != 4 or parts[:2] != ["properties", "products"]:
        raise EvidenceError("Unsupported source product pointer")
    try:
        number = int(parts[3])
        item = document["properties"]["products"][parts[2]][number]
        if not isinstance(item, dict) or number < 0:
            raise (KeyError("invalid product"))
        return item
    except (ValueError, KeyError, TypeError, IndexError) as exc:
        raise EvidenceError("Retained product pointer cannot be resolved") from exc


def inspect_critical_evidence(raw: bytes, source_url: str, captured_at: str,
                              provenance: str, source: str, product_type: str,
                              code: str, update_millis: int,
                              *, capture_headers: dict[str, str] | None = None) -> dict:
    """Measure verdict sensitivity to at most eleven labelled synthetic knockouts.

    Every simulated verdict is recomputed by the exact public v4 rule engine.
    The synthetic body is ephemeral and excluded from the response/export.
    """
    args = (source_url, captured_at, provenance, source, product_type, code, update_millis)
    options = {"capture_headers": capture_headers, "version": 4}
    baseline = make_passport(raw, *args, **options)
    doc = json.loads(raw)
    pointer = baseline["observations"]["selected_product_pointer"]
    previous_pointer = baseline["observations"]["earlier_product_pointer"]
    target = _product(doc, pointer)
    if (target.get("source"), target.get("code"), target.get("updateTime")) != (source, code, update_millis):
        raise EvidenceError("The source pointer does not match the selected product identity")
    before = {claim["id"]: claim["verdict"] for claim in baseline["claims"]
              if claim["id"] in TARGET_CLAIMS}
    scenarios = []

    def run(kind: str, title: str, affected_pointer: str, field: str | None = None) -> None:
        simulated = copy.deepcopy(doc)
        parts = _pointer_parts(affected_pointer)
        product_list = simulated["properties"]["products"][parts[2]]
        index = int(parts[3])
        if kind == "REMOVE_PRIOR_PRODUCT":
            product_list.pop(index)
        else:
            properties = _product(simulated, affected_pointer).get("properties")
            if not isinstance(properties, dict) or field not in properties:
                return
            del properties[field]
        # Re-serialization is intentionally *not* a capture and the resulting
        # hash or raw integrity verdict has no claim about original source bytes.
        synthetic_bytes = json.dumps(simulated, ensure_ascii=False, allow_nan=False,
                                     separators=(",", ":")).encode("utf-8")
        try:
            after_passport = make_passport(synthetic_bytes, *args, **options)
            after = {claim["id"]: claim["verdict"] for claim in after_passport["claims"]
                     if claim["id"] in TARGET_CLAIMS}
            lost = [identifier for identifier in TARGET_CLAIMS
                    if before[identifier] == "SUPPORTED" and after[identifier] != "SUPPORTED"]
            state = "EVALUATED"
        except EvidenceError:
            after, lost, state = {}, [], "UNASSESSABLE"
        scenarios.append({"id": kind.lower() + ("_" + field if field else ""),
                          "kind": kind, "label": title, "original_json_pointer": affected_pointer,
                          "removed_field": field, "status": state,
                          "simulated_verdicts": after, "supported_claims_lost": lost,
                          "synthetic_input": True})

    if previous_pointer:
        run("REMOVE_PRIOR_PRODUCT", "Remove the earlier included product", previous_pointer)
        changed = {entry["field"] for entry in baseline["observations"].get(
            "reported_qualified_estimate_value_changes", [])}
        if product_type == "origin":
            for field in FIELD_ORDER:
                if field in changed:
                    for label, affected in (("REMOVE_PRIOR_FIELD", previous_pointer),
                                            ("REMOVE_SELECTED_FIELD", pointer)):
                        run(label, f"Remove {field} from the " + (
                            "earlier" if label == "REMOVE_PRIOR_FIELD" else "selected") + " product",
                            affected, field)

    affected = sorted({identifier for case in scenarios
                       for identifier in case["supported_claims_lost"]})
    return {"schema": SCHEMA, "original_source_sha256": hashlib.sha256(raw).hexdigest(),
            "event_id": baseline["subject"]["event_id"],
            "selection": baseline["subject"], "original_verdicts": before,
            "synthetic_only": True, "original_bytes_preserved": True,
            "scenarios_tested": len(scenarios), "supported_claims_sensitive": affected,
            "scenarios": scenarios,
            "interpretation": (
                "Controlled leave-one-evidence-out *sensitivity* of selected v4 source-claim rules. "
                "No original response, signed passport, or upstream record was altered. "
                "An evaluated knockout is an artificial missing-data scenario, not an observed revision, "
                "a causal attribution, a guarantee against other missing evidence, or external validation. "
                "The retained source fingerprint applies ONLY to the untouched original input."),
            "limits": ("At most one preceding product and two field-side deletions per qualified "
                       "estimate field. Only three selected claim verdicts are compared; raw-byte "
                       "fingerprinting is excluded because synthetic bytes necessarily differ.")}
