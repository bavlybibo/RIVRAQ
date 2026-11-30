"""Method-aware addendum for multi-capture event-view comparisons.

Scientific Core v2 remains canonical and verifiable in historical ZIPs. V3
separately qualifies *numeric estimate changes* from processing-method
changes, and requires same identified magnitude type for magnitude deltas.
"""

from __future__ import annotations

from rivraq.scientific_core_v2 import PRIMARY, scientific_core_v2
from rivraq.science import Snapshot


MOMENT_MAGNITUDE_TYPES = frozenset({"mw", "mww", "mwc", "mwb", "mwr", "mwp"})


def scientific_core_v3(snapshots: list[Snapshot], parsed: list[dict]) -> dict:
    base = scientific_core_v2(snapshots, parsed)
    qualified = []
    for older, newer, transition in zip(parsed, parsed[1:], base["adjacent_transitions"]):
        source_qualified = bool(transition["publisher_update_prerequisites_met"])
        before_type = older.get("mag_type")
        after_type = newer.get("mag_type")
        matching_type = bool(before_type and after_type and
                             str(before_type).strip().lower() == str(after_type).strip().lower())
        changes = []
        blocked = []
        for field in PRIMARY:
            before, after = older.get(field), newer.get(field)
            if before == after:
                continue
            if before is None or after is None:
                blocked.append({"field": field, "reason": "MISSING_ESTIMATE_IN_ONE_CAPTURE"})
            elif field == "magnitude" and not matching_type:
                blocked.append({"field": field, "reason": "MAGNITUDE_METHOD_NOT_IDENTICAL"})
            elif source_qualified:
                changes.append(field)
            else:
                blocked.append({"field": field, "reason": "UNQUALIFIED_SOURCE_CAPTURE_PAIR"})
        qualified.append({
            "from_view": transition["from_view"],
            "to_view": transition["to_view"],
            "publisher_update_prerequisites_met": source_qualified,
            "source_method_changed": before_type != after_type,
            "magnitude_method_relation": ("SAME_REPORTED_METHOD" if matching_type else
                                          "CHANGED_REPORTED_METHOD" if before_type and after_type else
                                          "METHOD_NOT_ESTABLISHED"),
            "qualified_numeric_estimate_changes": changes,
            "blocked_numeric_estimate_changes": blocked,
        })
    changed = any(row["qualified_numeric_estimate_changes"] for row in qualified)
    energy = any(
        "magnitude" in row["qualified_numeric_estimate_changes"]
        and parsed[index]["mag_type"] is not None
        and str(parsed[index]["mag_type"]).strip().lower() in MOMENT_MAGNITUDE_TYPES
        for index, row in enumerate(qualified)
    )
    return {
        "schema": "rivraq-scientific-core-v3",
        "scope": "Captured source snapshots; not ComCat per-product history",
        "adjacent_qualified_transitions": qualified,
        "claim_gates": {
            "publisher_record_update_observed": base["claim_gates"]["publisher_record_update_observed"],
            "measured_estimate_change_observed": {
                "admissible": changed,
                "meaning": "At least one same-URL publisher-updated source capture pair contains a qualified numerical estimate change. A change in measurement method alone never satisfies this gate."},
            "energy_estimate_ratio_informative": {
                "admissible": energy,
                "meaning": "A changed numerical magnitude within the same explicitly reported recognized Mw estimator across a source-qualified adjacent capture pair; not physical earthquake movement."},
            "statistically_significant_relocation": base["claim_gates"]["statistically_significant_relocation"],
        },
        "legacy_v2_method_only_gate_warning": (
            "Scientific Core v2 counted a changed method alone under the measured-estimate gate. "
            "This v3 gate supersedes that inference without rewriting previously signed v2 values."),
    }
