"""Deterministic, evidence-gated ComCat claim passport and self-signed ZIP.

The source artifact is exact saved ComCat response bytes. Every claim identifies
its prerequisites and retained product JSON Pointers. Ed25519 authenticates the
*local signer* of a package, never upstream USGS provenance or seismic truth.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import io
import json
import zipfile
import zlib

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from rivraq.capsule import MAX_CAPSULE_BYTES, get_local_identity, public_pem
from rivraq.comcat_revisions import MAX_COMCAT_BYTES, parse_comcat_archive
from rivraq.science import EvidenceError


LEGACY_SCHEMA = "rivraq-claim-evidence-passport-v1"
SCHEMA = "rivraq-claim-evidence-passport-v2"
SCHEMA_V3 = "rivraq-claim-evidence-passport-v3"
SCHEMA_V4 = "rivraq-claim-evidence-passport-v4"
LEGACY_BUNDLE_SCHEMA = "rivraq-signed-claim-passport-bundle-v1"
BUNDLE_SCHEMA = "rivraq-signed-claim-passport-bundle-v2"
BUNDLE_SCHEMA_V3 = "rivraq-signed-claim-passport-bundle-v3"
BUNDLE_SCHEMA_V4 = "rivraq-signed-claim-passport-bundle-v4"
ESTIMATE_FIELDS = frozenset({"latitude", "longitude", "depth", "magnitude", "magnitude-type", "eventtime"})
EXACT_MEMBERS = frozenset({"passport.json", "source/comcat-original.geojson", "manifest.json",
                           "manifest.ed25519.sig", "signer_public.pem"})


def canonical(value: dict) -> bytes:
    """App-specific deterministic UTF-8 bytes, explicitly *not* RFC 8785."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def strict_json(raw: bytes) -> dict:
    try:
        value = json.loads(raw, parse_constant=lambda constant: (_ for _ in ()).throw(
            ValueError(f"Nonfinite JSON constant: {constant}")))
    except (ValueError, UnicodeError, TypeError, RecursionError) as exc:
        raise EvidenceError("Passport contains invalid strict JSON") from exc
    if not isinstance(value, dict):
        raise EvidenceError("Passport and manifest must be JSON objects")
    return value


def _claim(identifier: str, title: str, verdict: str, explanation: str,
           predicates: dict[str, bool], evidence: list[dict],
           blockers: list[str] | None = None) -> dict:
    return {"id": identifier, "title": title, "verdict": verdict,
            "explanation": explanation, "required_checks": predicates,
            "evidence": evidence, "missing_prerequisites": blockers or []}


def make_passport(raw: bytes, source_url: str, captured_at: str, provenance: str,
                  source: str, product_type: str, code: str, update_millis: int,
                  *, capture_headers: dict[str, str] | None = None,
                  version: int = 2, _parsed_report: dict | None = None) -> dict:
    """Build one source-bound result from a *specific* selected product version."""
    # Internal reuse for a bounded all-version replay. Public callers still
    # parse exact bytes; no signed field or canonical schema changes.
    report = _parsed_report if _parsed_report is not None else parse_comcat_archive(raw, source_url, captured_at, provenance)
    if not all(isinstance(value, str) and value for value in (source, product_type, code)):
        raise EvidenceError("Product source, type and code are required")
    if isinstance(update_millis, bool) or not isinstance(update_millis, int):
        raise EvidenceError("Select a valid product version update time")
    chain = next((candidate for candidate in report["chains"]
                  if (candidate["source"], candidate["type"], candidate["code"]) ==
                  (source, product_type, code)), None)
    if chain is None:
        raise EvidenceError("Selected source/type/code chain is not present in the bounded source report")
    pos = next((index for index, version in enumerate(chain["versions"])
                if version["update_millis"] == update_millis), None)
    if pos is None:
        raise EvidenceError("Selected version timestamp is not retained in that product chain")
    later = chain["versions"][pos]
    earlier = chain["versions"][pos - 1] if pos else None
    transition = chain["adjacent_transitions"][pos - 1] if pos else None
    changed = transition["reported_property_changes"] if transition else []
    primary_fields = [item for item in changed if item["field"] in ESTIMATE_FIELDS]
    version_refs = [version for version in (earlier, later) if version is not None]
    references = [{"source_sha256": report["raw_sha256"],
                   "product_object_sha256": version["product_object_sha256"],
                   "json_pointer": version["source_json_pointer"],
                   "update_time": version["update_time"],
                   "source": source, "product_type": product_type, "code": code}
                  for version in version_refs]
    prior = earlier is not None
    is_origin = product_type == "origin"
    has_fields = bool(changed)
    has_origin_values = bool(primary_fields)
    locally_checkable = hashlib.sha256(raw).hexdigest() == report["raw_sha256"]
    claims = [
        _claim("raw_body_integrity", "Original response bytes can be fingerprinted",
               "SUPPORTED" if locally_checkable else "WITHHELD",
               "SHA-256 identifies these retained bytes; it does not authenticate USGS as the publisher.",
               {"original_raw_bytes_retained": True, "sha256_matches_retained_bytes": locally_checkable},
               [{"source_sha256": report["raw_sha256"], "byte_count": len(raw)}]),
        _claim("same_product_revision", "Two included versions of the same product",
               "SUPPORTED" if prior else "INSUFFICIENT_EVIDENCE",
               "A previous included source/type/code version is present." if prior else
               "Only the selected version or the earliest included version can be evaluated here.",
               {"same_source_type_code": prior, "distinct_reported_update_time": prior}, references,
               [] if prior else ["Earlier included version for this same product identity"]),
        _claim("tracked_property_revision", "Tracked source-product properties differ",
               "SUPPORTED" if prior and has_fields else "NOT_OBSERVED" if prior else "INSUFFICIENT_EVIDENCE",
               f"{len(changed)} selected scalar properties differ between the adjacent retained product versions."
               if prior else "There is no earlier included product version available for this selection.",
               {"adjacent_product_versions_available": prior,
                "tracked_scalar_difference_observed": has_fields}, references,
               [] if prior else ["Earlier included same-product version"]),
        _claim("origin_estimate_revision", "Origin-product reported estimate changed",
               ("SUPPORTED" if prior and has_origin_values else
                "NOT_OBSERVED" if prior else "INSUFFICIENT_EVIDENCE") if is_origin else "NOT_APPLICABLE",
               (f"{len(primary_fields)} tracked origin-estimate fields differ, without a significance claim."
                if is_origin and prior else
                "The selected product is not type origin. A ShakeMap or impact product's magnitude/depth field must not be relabelled as an origin revision."
                if not is_origin else "Earlier origin product version is not included for this selection."),
               {"product_is_origin": is_origin, "prior_same_product_version": prior,
                "tracked_origin_estimate_difference": has_origin_values}, references,
               [] if is_origin and prior else
               ["An origin-type product is required"] if not is_origin else
               ["Earlier origin version in this source response"]),
        _claim("reconstructed_whole_event_history", "Earlier full-event state reconstructed",
               "WITHHELD",
               "ComCat's superseded product collection is not an archived previous whole-event GeoJSON response.",
               {"archived_complete_prior_event_response": False}, references,
               ["A separately captured complete prior event response"]),
        _claim("statistically_significant_relocation", "Relocation is statistically significant",
               "WITHHELD",
               "Changed reported coordinates do not establish a physical movement or its statistical significance.",
               {"validated_joint_location_covariance_model": False,
                "pre_registered_relocation_test": False}, references,
               ["Valid joint uncertainty/covariance model", "Predeclared relocation test"]),
        _claim("upstream_publisher_authentication", "USGS digitally attested this source",
               "WITHHELD",
               "The exact URL and local hash are provenance context, not a verified USGS digital signature.",
               {"upstream_signed_attestation_verified": False}, references,
               ["Independently verified upstream publisher attestation"]),
        _claim("linked_product_contents_analysed", "Linked product data files were analysed",
               "WITHHELD",
               "Only included GeoJSON product properties were analysed; linked ShakeMap, XML, grid and PDF bytes were not fetched.",
               {"referenced_product_content_downloaded": False}, references,
               ["Retained referenced file bytes and their validated content digests"]),
    ]
    overview = {state: sum(c["verdict"] == state for c in claims) for state in
                ("SUPPORTED", "NOT_OBSERVED", "INSUFFICIENT_EVIDENCE", "NOT_APPLICABLE", "WITHHELD")}
    # An optional, deliberately small PROV-O graph. These local fragment IDs
    # model RIVRAQ's derivation, not upstream-issued product identifier URIs.
    base_id = source_url + "#rivraq-capture-" + report["raw_sha256"]
    raw_entity = base_id + "-raw"
    activity = base_id + "-claim-check-" + str(update_millis)
    product_nodes = [{"@id": base_id + "-product-" + v["product_object_sha256"],
                      "@type": "prov:Entity",
                      "prov:wasDerivedFrom": {"@id": raw_entity}}
                     for v in version_refs]
    prov_graph = [
        {"@id": raw_entity, "@type": "prov:Entity"},
        *product_nodes,
        {"@id": activity, "@type": "prov:Activity",
         "prov:used": [{"@id": raw_entity}] +
         [{"@id": item["@id"]} for item in product_nodes]},
    ]
    for item in claims:
        prov_graph.append({"@id": activity + "-verdict-" + item["id"],
                           "@type": "prov:Entity", "prov:wasGeneratedBy": {"@id": activity},
                           "prov:wasDerivedFrom": [{"@id": raw_entity}] +
                           [{"@id": product["@id"]} for product in product_nodes]})
    passport = {
        "schema": LEGACY_SCHEMA,
        "subject": {"event_id": report["event_id"], "place": report["place"],
                    "source": source, "product_type": product_type, "code": code,
                    "selected_update_millis": update_millis,
                    "selected_update_time": later["update_time"],
                    "earlier_included_update_time": earlier["update_time"] if earlier else None},
        "original_response": {"url": source_url, "captured_at": captured_at,
                              "provenance_label": provenance,
                              "sha256": report["raw_sha256"], "byte_count": len(raw),
                              "upstream_signature_verified": False},
        "observations": {"reported_adjacent_property_changes": changed,
                         "reported_origin_estimate_field_changes": primary_fields if is_origin else [],
                         "selected_product_pointer": later["source_json_pointer"],
                         "earlier_product_pointer": earlier["source_json_pointer"] if earlier else None,
                         "tracked_fields_are_exhaustive": False,
                         "referenced_file_contents_downloaded": False},
        "verdict_counts": overview, "claims": claims,
        "provenance_graph": {"@context": {"prov": "http://www.w3.org/ns/prov#"},
                             "@graph": prov_graph,
                             "scope": "RIVRAQ-local derivation graph, not upstream-issued linked data"},
        "disclosure": "Local evidence interpretation only. No upstream digital attestation, covariance model, risk forecast, previous full-event GeoJSON, or product-linked file analysis is claimed.",
    }
    if version == 1:
        return passport
    if version not in (2, 3, 4):
        raise EvidenceError("Unsupported evidence passport version")
    # V2 is deliberately additive; the V1 byte contract is still re-creatable
    # for verification of previously exported signed bundles.
    passport["schema"] = SCHEMA
    allowed_headers = {key: str(capture_headers[key])[:512]
                       for key in ("Date", "ETag", "Last-Modified", "Content-Type")
                       if capture_headers and isinstance(capture_headers.get(key), str)}
    http_status = (capture_headers or {}).get("HTTP-Status")
    http_status = (int(http_status) if isinstance(http_status, str) and http_status.isdigit()
                   and 100 <= int(http_status) <= 599 else None)
    retrieval_method = ((capture_headers or {}).get("Retrieval-Method")
                        if (capture_headers or {}).get("Retrieval-Method") == "GET" else None)
    passport["capture_metadata"] = {
        "source_response_sha256": report["raw_sha256"],
        "source_response_bytes": len(raw),
        "source_url": source_url,
        "local_capture_clock": captured_at,
        "local_capture_clock_basis": ("acquisition clock recorded on HTTP fetch" if provenance == "official-api"
                                      else "file modification time of bundled archive; original HTTP clock not preserved"),
        "acquisition_class": provenance,
        "http_status_recorded": http_status,
        "retrieval_method_recorded": retrieval_method,
        "http_response_headers_recorded": allowed_headers,
        "headers_preserved_at_acquisition": bool(allowed_headers),
        "upstream_signature_verified": False,
        "metadata_scope": "Locally recorded acquisition context only; not independently authenticated USGS headers or timestamps.",
    }
    suggestions = {
        "same_product_revision": ("Capture an earlier product version with the same source, type and code.",
                                  "Matching source/type/code versions show a product revision, not an archived prior whole-event state."),
        "tracked_property_revision": ("Compare two included versions of the same source/type/code product.",
                                      "If both versions are present but tracked properties match, report NOT OBSERVED, not missing data."),
        "origin_estimate_revision": ("Select an origin-type product with two included versions.",
                                    "A ShakeMap or moment-tensor revision cannot establish a change in the origin estimate."),
        "reconstructed_whole_event_history": ("Obtain an independently archived, complete earlier event GeoJSON response.",
                                               "Superseded product objects are not equivalent to a past whole-event response."),
        "statistically_significant_relocation": ("Retain a validated location-uncertainty/covariance model and predeclared test.",
                                                 "A distance between point estimates alone does not establish statistical significance."),
        "upstream_publisher_authentication": ("Obtain and verify an independently anchored upstream digital attestation.",
                                               "HTTPS retrieval, SHA-256 and the RIVRAQ local signature do not authenticate publisher-issued bytes."),
        "linked_product_contents_analysed": ("Download the referenced product content and retain its bytes and verified digest.",
                                             "Properties and URLs in GeoJSON are not analysis of linked grids, XML, PDFs or ShakeMap files."),
        "raw_body_integrity": ("Retain the original exact response bytes and recompute SHA-256.",
                               "A matching digest checks local byte integrity only."),
    }
    for claim in passport["claims"]:
        action, rationale = suggestions[claim["id"]]
        claim["evidence_gap"] = {
            "needed": list(claim["missing_prerequisites"]),
            "next_action": ("No additional evidence required for this limited claim." if
                            claim["verdict"] in {"SUPPORTED", "NOT_OBSERVED", "NOT_APPLICABLE"} else action),
            "why_it_matters": rationale,
            "is_unverified_or_missing": claim["verdict"] in {"WITHHELD", "INSUFFICIENT_EVIDENCE"},
        }
    evidence_nodes = [
        {"id": "raw", "kind": "source", "label": "Exact retained response", "available": True},
        {"id": "prior", "kind": "evidence", "label": "Previous same-product version", "available": prior},
        {"id": "properties", "kind": "observation", "label": "Tracked scalar differences", "available": prior and has_fields},
        {"id": "origin", "kind": "scope", "label": "Origin product selected", "available": is_origin},
        {"id": "origin_fields", "kind": "observation", "label": "Origin estimate field difference", "available": prior and is_origin and has_origin_values},
        {"id": "prior_event", "kind": "missing", "label": "Complete archived earlier event", "available": False},
        {"id": "covariance", "kind": "missing", "label": "Validated joint covariance and test", "available": False},
        {"id": "attestation", "kind": "missing", "label": "Publisher-signed attestation", "available": False},
        {"id": "linked_files", "kind": "missing", "label": "Downloaded linked contents", "available": False},
    ]
    dependencies = {
        "raw_body_integrity": ["raw"],
        "same_product_revision": ["raw", "prior"],
        "tracked_property_revision": ["prior", "properties"],
        "origin_estimate_revision": ["origin", "prior", "origin_fields"],
        "reconstructed_whole_event_history": ["prior_event"],
        "statistically_significant_relocation": ["covariance"],
        "upstream_publisher_authentication": ["attestation"],
        "linked_product_contents_analysed": ["linked_files"],
    }
    passport["evidence_impact_graph"] = {
        "schema": "rivraq-evidence-dependency-graph-v1",
        "interpretation": "Rule dependency graph for RIVRAQ claim decisions; not causal geophysics, source trust, or statistical likelihood.",
        "nodes": evidence_nodes + [{"id": "claim:" + c["id"], "kind": "claim", "label": c["title"], "verdict": c["verdict"]}
                                    for c in passport["claims"]],
        "edges": [{"from": need, "to": "claim:" + cid, "relation": "required_or_scope_evidence"}
                  for cid, needs in dependencies.items() for need in needs],
    }
    if version in (3, 4):
        # Keep V1/V2 canonical output byte-for-byte reproducible. This additive
        # V3 contract separates an unavailable value from a numeric revision.
        passport["schema"] = SCHEMA_V3
        passport["observations"]["reported_measured_value_changes"] = (
            transition.get("reported_measured_value_changes", []) if transition else [])
        passport["observations"]["reported_field_availability_changes"] = (
            transition.get("reported_field_availability_changes", []) if transition else [])
        passport["observations"]["product_status_transition"] = (
            transition.get("status_transition") if transition else None)
        passport["scientific_contract_v3"] = {
            "version": 1,
            "scope": "Same source/type/code product versions in one captured response only",
            "observation_rule": "Two scalar values that are both present and not deleted must differ; a newly available value is not proof of a changed estimate",
            "status_rule": "Deleted product versions are status evidence, never input to an origin point-estimate displacement test",
            "origin_estimate_value_changed": bool(
                is_origin and transition and any(
                    change["field"] in ESTIMATE_FIELDS
                    for change in transition.get("reported_measured_value_changes", []))),
            "note": "Legacy V2 verdicts are preserved as historical limited-property claims. Contract V3 is a separately inspectable stronger inference gate.",
        }
        if is_origin and prior:
            measured_origin_change = passport["scientific_contract_v3"]["origin_estimate_value_changed"]
            legacy_origin_claim = next(claim for claim in passport["claims"]
                                       if claim["id"] == "origin_estimate_revision")
            if not measured_origin_change and legacy_origin_claim["verdict"] == "SUPPORTED":
                legacy_origin_claim["verdict"] = "INSUFFICIENT_EVIDENCE"
                legacy_origin_claim["explanation"] = (
                    "A tracked origin field became available or unavailable, but there are not two "
                    "present non-deleted reported estimates establishing a changed value.")
                legacy_origin_claim["missing_prerequisites"] = [
                    "Two non-deleted versions with both relevant estimate values present"]
                legacy_origin_claim["evidence_gap"]["needed"] = list(
                    legacy_origin_claim["missing_prerequisites"])
                legacy_origin_claim["evidence_gap"]["next_action"] = (
                    "Inspect two present comparable non-deleted origin estimates.")
                legacy_origin_claim["evidence_gap"]["is_unverified_or_missing"] = True
        for item in passport["evidence_impact_graph"]["nodes"]:
            if item["id"].startswith("claim:"):
                item["verdict"] = next(c["verdict"] for c in passport["claims"]
                                       if c["id"] == item["id"].split(":", 1)[1])
        passport["verdict_counts"] = {state: sum(claim["verdict"] == state for claim in passport["claims"])
                                      for state in overview}
        reference_nodes = [{"id": version_ref["product_object_sha256"],
                            "source_json_pointer": version_ref["source_json_pointer"],
                            "update_time": version_ref["update_time"],
                            "source": source, "product_type": product_type, "code": code,
                            "hash_kind": "canonicalized product-object JSON; not source response raw bytes"}
                           for version_ref in version_refs]
        passport["observed_product_lineage_graph"] = {
            "schema": "rivraq-observed-product-lineage-v1",
            "nodes": reference_nodes,
            "edges": ([{"from": reference_nodes[0]["id"],
                       "to": reference_nodes[1]["id"],
                       "relation": "same_product_supersedes",
                       "evidence": [reference_nodes[0]["source_json_pointer"],
                                    reference_nodes[1]["source_json_pointer"]]}]
                      if len(reference_nodes) == 2 else []),
            "limitations": "Verified same-product version ordering only. No observed cross-product dependency, causal pathway or linked-file analysis is asserted.",
        }
    if version == 4:
        # Signed V1/V2/V3 bundles must continue to reproduce their original
        # canonical bytes. V4 is a new schema for stricter method-aware gates.
        passport["schema"] = SCHEMA_V4
        qualified = transition.get("reported_qualified_estimate_value_changes", []) if transition else []
        blocked = transition.get("reported_blocked_estimate_value_changes", []) if transition else []
        method_changes = transition.get("reported_measurement_method_changes", []) if transition else []
        comparison = transition.get("reported_magnitude_method_comparison") if transition else None
        passport["observations"].update({
            "reported_qualified_estimate_value_changes": qualified,
            "reported_blocked_estimate_value_changes": blocked,
            "reported_estimate_format_only_changes": (
                transition.get("reported_estimate_format_only_changes", []) if transition else []),
            "reported_measurement_method_changes": method_changes,
            "reported_magnitude_method_comparison": comparison,
        })
        origin_qualified = bool(is_origin and qualified)
        origin_blocked = bool(is_origin and blocked)
        passport["scientific_contract_v4"] = {
            "version": 1,
            "scope": "Adjacent nondeleted same-source/type/code product versions within one retained response",
            "qualified_origin_value_revision_observed": origin_qualified,
            "magnitude_method_relation": comparison["relation"] if comparison else "NOT_COMPARABLE",
            "method_change_observed": bool(method_changes),
            "method_field_changes": method_changes,
            "blocked_scientific_estimate_changes": blocked,
            "raw_format_only_estimate_changes": (
                transition.get("reported_estimate_format_only_changes", []) if transition else []),
            "scientific_rule": (
                "Magnitude values must be finite and share the same explicitly reported magnitude method; "
                "coordinate/time fields must parse to valid comparable quantities. Deleted products, "
                "newly supplied values, invalid numbers and text-only changes cannot establish an estimate revision."),
            "limitations": (
                "A qualified difference is descriptive within the source; unknown location method, "
                "uncertainty/covariance, upstream attestation and physical earthquake movement remain unverified."),
        }
        if is_origin and prior:
            claim = next(c for c in passport["claims"] if c["id"] == "origin_estimate_revision")
            if origin_qualified:
                claim["verdict"] = "SUPPORTED"
                claim["explanation"] = (
                    f"{len(qualified)} finite, appropriately scoped origin estimate field(s) differ. "
                    "This is a source-reported descriptive revision, not a validated geophysical movement or statistical test.")
                claim["missing_prerequisites"] = []
            elif origin_blocked:
                claim["verdict"] = "INSUFFICIENT_EVIDENCE"
                claim["explanation"] = (
                    "Source fields differ, but the changed estimates are deleted, unavailable, invalid, "
                    "or use unverified/incompatible measurement methods; numerical comparability is withheld.")
                claim["missing_prerequisites"] = [
                    "Two valid nondeleted source estimates with compatible documented measurement methods"]
            else:
                claim["verdict"] = "NOT_OBSERVED"
                claim["explanation"] = (
                    "No qualified numeric/time origin estimate revision is observable in the tracked fields. "
                    "A review status or measurement-method change alone is not a changed estimate.")
                claim["missing_prerequisites"] = []
            claim["required_checks"]["qualified_estimate_value_difference"] = origin_qualified
            claim["evidence_gap"]["needed"] = list(claim["missing_prerequisites"])
            claim["evidence_gap"]["is_unverified_or_missing"] = claim["verdict"] == "INSUFFICIENT_EVIDENCE"
            claim["evidence_gap"]["next_action"] = (
                "Inspect actual numeric/time source fields and method identity on two nondeleted product versions."
                if origin_blocked else "No additional evidence needed for this deliberately limited observation.")
        for node in passport["evidence_impact_graph"]["nodes"]:
            if node["id"] == "origin_fields":
                node["available"] = origin_qualified
            if node["id"].startswith("claim:"):
                node["verdict"] = next(c["verdict"] for c in passport["claims"]
                                       if c["id"] == node["id"].split(":", 1)[1])
        passport["verdict_counts"] = {
            state: sum(claim["verdict"] == state for claim in passport["claims"])
            for state in overview}
    return passport


def make_signed_bundle(raw: bytes, passport: dict) -> bytes:
    if passport.get("schema") not in {SCHEMA_V4, SCHEMA_V3, SCHEMA, LEGACY_SCHEMA} or passport["original_response"]["sha256"] != hashlib.sha256(raw).hexdigest():
        raise EvidenceError("Passport does not match the exact source bytes")
    signer = get_local_identity()
    key_bytes = public_pem(signer)
    passport_bytes = canonical(passport)
    manifest = {
        "schema": {SCHEMA_V4: BUNDLE_SCHEMA_V4, SCHEMA_V3: BUNDLE_SCHEMA_V3, SCHEMA: BUNDLE_SCHEMA,
                   LEGACY_SCHEMA: LEGACY_BUNDLE_SCHEMA}[passport["schema"]],
        "serialization": "sorted UTF-8 JSON; not RFC 8785 JCS",
        "signed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "issuer": "Local RIVRAQ key — NOT a USGS signature",
        "passport_sha256": hashlib.sha256(passport_bytes).hexdigest(),
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "signer_public_sha256": hashlib.sha256(key_bytes).hexdigest(),
    }
    signed = canonical(manifest)
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=7) as archive:
        archive.writestr("manifest.json", signed)
        archive.writestr("manifest.ed25519.sig", signer.sign(signed))
        archive.writestr("signer_public.pem", key_bytes)
        archive.writestr("passport.json", passport_bytes)
        archive.writestr("source/comcat-original.geojson", raw)
    if output.tell() > MAX_CAPSULE_BYTES:
        raise EvidenceError("Signed evidence passport bundle exceeds 10 MB")
    return output.getvalue()


def verify_signed_bundle(payload: bytes, trusted_public_pem: bytes | None = None) -> dict:
    if not payload or len(payload) > MAX_CAPSULE_BYTES:
        raise EvidenceError("Passport ZIP must be at most 10 MB")
    try:
        archive = zipfile.ZipFile(io.BytesIO(payload), "r")
    except (OSError, zipfile.BadZipFile) as exc:
        raise EvidenceError("Passport ZIP is unreadable") from exc
    with archive:
        names = archive.namelist()
        if len(names) != len(EXACT_MEMBERS) or set(names) != EXACT_MEMBERS:
            raise EvidenceError("Passport ZIP members are missing, duplicated or unsupported")
        limits = {"manifest.json": 16_000, "manifest.ed25519.sig": 64,
                  "signer_public.pem": 2_000, "passport.json": 200_000,
                  "source/comcat-original.geojson": MAX_COMCAT_BYTES}
        for info in archive.infolist():
            if info.file_size > limits[info.filename]:
                raise EvidenceError("Passport member exceeds its fixed decompressed limit")
        if sum(info.file_size for info in archive.infolist()) > MAX_CAPSULE_BYTES:
            raise EvidenceError("Passport ZIP decompressed body exceeds its size limit")
        def read(member: str) -> bytes:
            try:
                return archive.read(member)
            except (zipfile.BadZipFile, zipfile.LargeZipFile, zlib.error, EOFError,
                    OSError, RuntimeError, KeyError, ValueError, NotImplementedError) as exc:
                raise EvidenceError(f"Damaged passport ZIP member: {member}") from exc
        manifest_raw, signature = read("manifest.json"), read("manifest.ed25519.sig")
        signer_key, passport_raw, raw = (read("signer_public.pem"), read("passport.json"),
                                         read("source/comcat-original.geojson"))
        try:
            manifest, passport = strict_json(manifest_raw), strict_json(passport_raw)
            key = serialization.load_pem_public_key(signer_key)
            if not isinstance(key, Ed25519PublicKey) or len(signature) != 64:
                raise EvidenceError("Passport signature key or signature has invalid type")
            key.verify(signature, manifest_raw)
        except (InvalidSignature, ValueError, TypeError) as exc:
            raise EvidenceError("Passport signature, signer key or JSON is invalid") from exc
        expected = {SCHEMA_V4: BUNDLE_SCHEMA_V4, SCHEMA_V3: BUNDLE_SCHEMA_V3, SCHEMA: BUNDLE_SCHEMA,
                    LEGACY_SCHEMA: LEGACY_BUNDLE_SCHEMA}
        if (not isinstance(passport.get("schema"), str)
                or passport["schema"] not in expected
                or manifest.get("schema") != expected[passport["schema"]]
                or manifest_raw != canonical(manifest) or passport_raw != canonical(passport)):
            raise EvidenceError("Passport schema or canonical byte contract is invalid")
        if (manifest.get("signer_public_sha256") != hashlib.sha256(signer_key).hexdigest()
                or manifest.get("source_sha256") != hashlib.sha256(raw).hexdigest()
                or manifest.get("passport_sha256") != hashlib.sha256(passport_raw).hexdigest()):
            raise EvidenceError("Passport or original source bytes differ from signed hashes")
        subject, original = passport.get("subject"), passport.get("original_response")
        if not isinstance(subject, dict) or not isinstance(original, dict):
            raise EvidenceError("Passport selection or source metadata is absent")
        required_subject = ("source", "product_type", "code", "selected_update_millis")
        required_original = ("url", "captured_at", "provenance_label")
        if any(k not in subject for k in required_subject) or any(k not in original for k in required_original):
            raise EvidenceError("Signed passport is missing required source or product selectors")
        if any(not isinstance(original[key], str) or not original[key]
               for key in required_original):
            raise EvidenceError("Signed passport source metadata requires nonempty strings")
        metadata = passport.get("capture_metadata")
        if passport["schema"] != LEGACY_SCHEMA:
            if (not isinstance(metadata, dict)
                    or not isinstance(metadata.get("http_response_headers_recorded"), dict)
                    or any(not isinstance(key, str) or not isinstance(value, str)
                           for key, value in metadata["http_response_headers_recorded"].items())):
                raise EvidenceError("Signed passport capture metadata or headers are malformed")
            status = metadata.get("http_status_recorded")
            if status is not None and (type(status) is not int or not 100 <= status <= 599):
                raise EvidenceError("Signed passport HTTP status is malformed")
            if metadata.get("retrieval_method_recorded") not in (None, "GET"):
                raise EvidenceError("Signed passport retrieval method is malformed")
        recomputed = make_passport(raw, original["url"], original["captured_at"],
                                   original["provenance_label"], subject["source"],
                                   subject["product_type"], subject["code"],
                                   subject["selected_update_millis"],
                                   version={SCHEMA_V4: 4, SCHEMA_V3: 3, SCHEMA: 2, LEGACY_SCHEMA: 1}[passport["schema"]],
                                   capture_headers=({**passport.get("capture_metadata", {}).get("http_response_headers_recorded", {}),
                                                     "HTTP-Status": str(passport["capture_metadata"]["http_status_recorded"])
                                                     if passport.get("capture_metadata", {}).get("http_status_recorded") is not None else "",
                                                     "Retrieval-Method": passport.get("capture_metadata", {}).get("retrieval_method_recorded")}
                                                    if passport["schema"] in {SCHEMA_V4, SCHEMA_V3, SCHEMA} else None))
        if recomputed != passport:
            raise EvidenceError("Signed claim verdicts do not recompute from the included original source")
    return {"integrity": "PASS", "claim_recomputation": "PASS",
            "claims_checked": len(passport["claims"]), "subject": passport["subject"],
            "signer_public_sha256": hashlib.sha256(signer_key).hexdigest(),
            "signer_trusted_by_local_anchor": trusted_public_pem == signer_key if trusted_public_pem else False,
            "upstream_source_signature": "NOT VERIFIED / NOT PROVIDED",
            "meaning": "Local integrity, signer consistency and rederived claims are checked; an independently anchored signer and upstream source authenticity are separate questions."}
