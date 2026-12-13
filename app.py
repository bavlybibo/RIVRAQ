"""RIVRAQ local-only interactive source/evidence research workbench."""

from __future__ import annotations

from datetime import datetime, timezone
import io
import json
import re
import threading
import zipfile
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request as UrlRequest, build_opener

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from rivraq import __version__
from rivraq.capsule import MAX_CAPSULE_BYTES, build_capsule, local_public_if_exists, verify_capsule
from rivraq.claim_passport import make_passport, make_signed_bundle, verify_signed_bundle
from rivraq.claim_survival import replay_origin_assertions
from rivraq.comcat_revisions import MAX_COMCAT_BYTES, official_query, parse_comcat_archive
from rivraq.comcat_store import index_comcat, load_latest_comcat, store_comcat
from rivraq.data_quality import audit_feed, catalog_feed
from rivraq.evidence_corpus import CAPTURE_CLOCKS, _pinned_bytes, corpus_inventory, evaluate_reference
from rivraq.history import available_events, history_info, load_snapshots, store_snapshot
from rivraq.provenance import evidence_receipt
from rivraq.evidence_atlas import atlas_trace
from rivraq.science import EvidenceError, MAX_RAW_BYTES, Snapshot, make_fixture, parse_event, report_for


BASE = Path(__file__).resolve().parent
app = FastAPI(title="RIVRAQ — Offline Evidence Continuity Prototype", version=__version__, docs_url="/api/docs")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")


@app.middleware("http")
async def protect_local_origin(request: Request, call_next):
    """Reject DNS-rebinding hosts and browser-initiated cross-site API use.

    The process binds only to 127.0.0.1, but loopback alone does not defend
    against hostile web pages using browsers to address a local HTTP service.
    TestClient's conventional `testserver` hostname is accepted for tests.
    This is a local prototype boundary, not user authentication.
    """
    host = request.headers.get("host", "")
    host_name = host.partition(":")[0].lower().rstrip(".")
    if host_name not in {"127.0.0.1", "localhost", "testserver"}:
        return JSONResponse({"detail": "RIVRAQ accepts loopback hostnames only"}, status_code=403)

    if request.url.path.startswith("/api/"):
        fetch_site = request.headers.get("sec-fetch-site", "").lower()
        origin = request.headers.get("origin")
        if fetch_site in {"cross-site", "same-site"}:
            return JSONResponse({"detail": "Cross-site access to the local evidence API is blocked"}, status_code=403)
        if origin:
            try:
                parsed = urlsplit(origin)
            except ValueError:
                return JSONResponse({"detail": "Invalid Origin header"}, status_code=403)
            if (parsed.scheme, parsed.netloc.lower()) != (request.url.scheme, host.lower()):
                return JSONResponse({"detail": "Cross-origin access to the local evidence API is blocked"}, status_code=403)

    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = "frame-ancestors 'none'"
    return response
DEMO = make_fixture()
CURATED_PATH = BASE / "data" / "usgs_event_us6000ue97_2026-11-29.geojson"
CURATED_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us6000ue97"
FEED_PATH = BASE / "data" / "usgs_4p5_week_capture_2026-11-29.json"
FEED_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson"
FEED_CAPTURE_DESCRIPTION = "Saved 2026-11-29 17:20:10 UTC; local filesystem write time"
# UTC timestamp derived from the raw download file's modification time, not an
# upstream signed timestamp. The original HTTP headers were not archived.
CURATED = [Snapshot(
    raw=_pinned_bytes("us6000ue97"), source_url=CURATED_URL,
    captured_at=CAPTURE_CLOCKS["us6000ue97"], provenance="official-curated"
)]
LIVE: dict[str, list[Snapshot]] = {}
LOCK = threading.Lock()
MAX_INPUT_BYTES = MAX_CAPSULE_BYTES
EVENT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{3,48}$")
COMCAT_CASE_IDS = ("us6000ue3p", "us6000ucvm", "us6000ud6h")
COMCAT_CASE_FILES = {
    identifier: BASE / "data" / f"comcat_{identifier}_superseded_2026-11-29.geojson"
    for identifier in COMCAT_CASE_IDS
}


class _RefuseOfficialRedirects(HTTPRedirectHandler):
    """Do not contact a second host when acquiring purported official evidence."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise EvidenceError("Official source redirected; no redirected response may be saved as USGS evidence")


def _open_official(request: UrlRequest, *, timeout: int):
    """Fixed-origin fetch with redirects disabled, including same-host redirects."""
    return build_opener(_RefuseOfficialRedirects()).open(request, timeout=timeout)


def _official_response(request: UrlRequest, expected_url: str, *, timeout: int,
                       max_bytes: int) -> tuple[bytes, dict[str, str]]:
    """Read exact bytes only after checking effective URL and HTTP success.

    An HTTPS connection and recorded response headers are acquisition context,
    not cryptographic proof that USGS issued the response.
    """
    try:
        with _open_official(request, timeout=timeout) as reply:
            actual_url = reply.geturl()
            if not isinstance(actual_url, str) or actual_url != expected_url:
                raise EvidenceError("Effective official source URL differs from requested canonical URL")
            status = getattr(reply, "status", None)
            if type(status) is not int or status != 200:
                raise EvidenceError(f"Official source HTTP status is not 200 ({status!r})")
            content_type = reply.headers.get("Content-Type")
            if isinstance(content_type, str) and content_type.split(";", 1)[0].strip().lower() not in {
                    "application/json", "application/geo+json", "application/geojson"}:
                raise EvidenceError("Official source did not return a JSON Content-Type")
            raw = reply.read(max_bytes + 1)
            headers = {name: reply.headers.get(name) for name in
                       ("Date", "ETag", "Last-Modified", "Content-Type")
                       if isinstance(reply.headers.get(name), str)}
            headers["HTTP-Status"] = "200"
            headers["Retrieval-Method"] = "GET"
            return raw, headers
    except (URLError, HTTPError, OSError, TimeoutError) as exc:
        raise HTTPException(503, detail=f"Official source unavailable ({type(exc).__name__}); no substitute data was used") from exc


async def read_bounded(request: Request, limit: int, label: str) -> bytes:
    """Enforce limits even when Content-Length is missing or misleading."""
    raw_length = request.headers.get("content-length")
    if raw_length is not None:
        try:
            declared = int(raw_length)
        except ValueError as exc:
            raise HTTPException(400, detail="Invalid Content-Length") from exc
        if declared < 0:
            raise HTTPException(400, detail="Invalid Content-Length")
        if declared > limit:
            raise HTTPException(413, detail=f"{label} exceeds {limit:,} bytes")
    collected = bytearray()
    async for chunk in request.stream():
        if len(collected) + len(chunk) > limit:
            raise HTTPException(413, detail=f"{label} exceeds {limit:,} bytes")
        collected.extend(chunk)
    return bytes(collected)


async def capture_payload(request: Request) -> dict[str, Any]:
    raw = await read_bounded(request, 4096, "Capture request")
    try:
        payload = json.loads(raw)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise HTTPException(422, detail="Capture request must be a JSON object with an event_id") from exc
    if not isinstance(payload, dict):
        raise HTTPException(422, detail="Capture request must be a JSON object with an event_id")
    return payload


@app.get("/")
def homepage() -> FileResponse:
    return FileResponse(BASE / "static" / "dashboard.html")


# Each browser-workspace path must be loadable and refreshable directly. The
# frontend controls intra-workspace navigation without reloading source state.
@app.get("/explore")
@app.get("/compare")
@app.get("/history")
@app.get("/passport")
@app.get("/lab")
@app.get("/verify")
@app.get("/research")
def workspace_page() -> FileResponse:
    return FileResponse(BASE / "static" / "dashboard.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": __version__, "prototype": True, "local_only": True}


@app.get("/api/demo")
def demo() -> dict:
    return report_for(DEMO)


@app.get("/api/official-curated")
def official_curated() -> dict:
    """Real source snapshot in project data; no synthetic revision invented."""
    return report_for(CURATED)


@app.get("/api/research/quality")
def research_quality() -> dict:
    return audit_feed(_bundled_source("4p5_week"), FEED_URL, FEED_CAPTURE_DESCRIPTION)


@app.get("/api/research/catalog")
def research_catalog() -> dict:
    """Expose the archived feed's *actual* summary rows for local inspection."""
    return catalog_feed(_bundled_source("4p5_week"), FEED_URL, FEED_CAPTURE_DESCRIPTION)


@app.get("/api/research/corpus")
def research_corpus() -> dict:
    """Pinned source bodies and grain-aware archived product/summary inventory."""
    return corpus_inventory()


@app.get("/api/research/claim-reference")
def research_claim_reference() -> dict:
    """Frozen curator labels versus the Claim Engine; not external validation."""
    return evaluate_reference()


def _bundled_source(key: str) -> bytes:
    try:
        return _pinned_bytes(key)
    except (EvidenceError, OSError) as exc:
        raise HTTPException(503, detail="Bundled source unavailable or frozen SHA-256 mismatch; no substitute data used") from exc


def _comcat_archived_bytes(event_id: str, curated: bool = False) -> tuple[bytes, str, str, str, dict]:
    if not EVENT_ID_RE.fullmatch(event_id):
        raise HTTPException(422, detail="Invalid event ID")
    saved = None if curated else load_latest_comcat(event_id)
    if saved is not None:
        raw, url, acquired, headers = saved
        return raw, url, acquired, "official-api", headers
    path = COMCAT_CASE_FILES.get(event_id)
    if path is None or not path.is_file():
        raise HTTPException(404, detail="No archived ComCat product history for that event. Use Capture official history first.")
    return _bundled_source(event_id), official_query(event_id), CAPTURE_CLOCKS[event_id], "official-curated", {}


@app.get("/api/comcat/cases")
def comcat_cases() -> dict:
    """Pinned bundled cases remain stable after new user-directed captures."""
    examples = []
    for identifier, path in COMCAT_CASE_FILES.items():
        if not path.is_file():
            continue
        clock = CAPTURE_CLOCKS[identifier]
        report = parse_comcat_archive(_bundled_source(identifier), official_query(identifier), clock, "official-curated")
        examples.append({key: report[key] for key in (
            "event_id", "place", "raw_sha256", "raw_byte_count",
            "genuine_version_chains", "superseded_product_versions", "captured_at", "provenance")})
    return {"curated_cases": examples, "locally_captured_events": index_comcat(),
            "scope": "Real previous ComCat product objects, not reconstructed prior whole-event responses"}


@app.get("/api/comcat/case/{event_id}")
def comcat_case(event_id: str, view: str = "latest") -> dict:
    if view not in {"latest", "curated"}:
        raise HTTPException(422, detail="Unknown source view")
    raw, url, acquired, provenance, headers = _comcat_archived_bytes(event_id, curated=view == "curated")
    result = parse_comcat_archive(raw, url, acquired, provenance)
    result["http_headers"] = headers
    return result


@app.get("/api/comcat/replay/{event_id}")
def comcat_reported_assertion_replay(event_id: str, source: str, product_type: str,
                                    code: str, view: str = "latest") -> dict:
    """Replay reported baseline assertions without inventing historic event snapshots."""
    if view not in {"latest", "curated"}:
        raise HTTPException(422, detail="Unknown source view")
    raw, url, acquired, provenance, _headers = _comcat_archived_bytes(event_id, curated=view == "curated")
    report = parse_comcat_archive(raw, url, acquired, provenance)
    try:
        return replay_origin_assertions(report, source=source, product_type=product_type, code=code)
    except EvidenceError as exc:
        raise HTTPException(422, detail=str(exc)) from exc


@app.get("/api/comcat/raw/{event_id}")
def comcat_raw(event_id: str, view: str = "latest") -> Response:
    """Download the original saved HTTPS response bytes; no reserialization."""
    if view not in {"latest", "curated"}:
        raise HTTPException(422, detail="Unknown source view")
    raw, url, acquired, provenance, headers = _comcat_archived_bytes(event_id, curated=view == "curated")
    parse_comcat_archive(raw, url, acquired, provenance)
    return Response(raw, media_type="application/geo+json", headers={
        "Content-Disposition": f'attachment; filename="comcat-{event_id}-includesuperseded.geojson"',
        "Cache-Control": "no-store",
    })


@app.post("/api/comcat/fetch")
def capture_comcat_history(payload: dict[str, Any] = Depends(capture_payload)) -> dict:
    """User-triggered, exact-host, bounded official ComCat version lookup."""
    event_id = payload.get("event_id")
    try:
        url = official_query(event_id)
    except EvidenceError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    request = UrlRequest(url, headers={
        "Accept": "application/json", "User-Agent": f"RIVRAQ-Research/{__version__} (source-aware local evidence viewer)",
    })
    try:
        raw, headers = _official_response(request, url, timeout=12, max_bytes=MAX_COMCAT_BYTES)
    except EvidenceError as exc:
        raise HTTPException(502, detail=f"Official ComCat source refused: {exc}") from exc
    if len(raw) > MAX_COMCAT_BYTES:
        raise HTTPException(413, detail="Official ComCat response exceeds the 5 MB local-history limit. No partial record was saved.")
    acquired = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    try:
        report, added = store_comcat(raw, url, acquired, headers)
    except EvidenceError as exc:
        raise HTTPException(502, detail=f"Official ComCat response did not meet the version-history contract: {exc}") from exc
    return {"report": report, "new_raw_response": added,
            "note": "Saved actual response bytes and available HTTP headers locally. Historical product versions are not old full-event GeoJSON views or signed USGS attestations."}


def _selected_product_passport(event_id: str, view: str, source: str,
                               product_type: str, code: str, update_millis: int,
                               passport_version: int = 2) -> tuple[bytes, dict]:
    if view not in {"latest", "curated"}:
        raise HTTPException(422, detail="Unknown ComCat source view")
    if passport_version not in {2, 3, 4}:
        raise HTTPException(422, detail="Only evidence passports v2, v3 and v4 may be generated")
    raw, url, acquired, provenance, headers = _comcat_archived_bytes(event_id, curated=view == "curated")
    try:
        passport = make_passport(raw, url, acquired, provenance, source, product_type, code, update_millis,
                                 capture_headers=headers, version=passport_version)
    except EvidenceError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    return raw, passport


@app.get("/api/passport/bundle/{event_id}")
def downloadable_claim_passport(event_id: str, source: str, product_type: str,
                                code: str, update_millis: int, view: str = "latest",
                                passport_version: int = 2) -> Response:
    raw, passport = _selected_product_passport(event_id, view, source, product_type, code, update_millis,
                                              passport_version)
    try:
        bundle = make_signed_bundle(raw, passport)
    except EvidenceError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    return Response(bundle, media_type="application/zip", headers={
        "Content-Disposition": f'attachment; filename="rivraq-{event_id}-claim-evidence-passport.zip"',
        "Cache-Control": "no-store",
    })


@app.get("/api/passport/criticality/{event_id}")
def inspect_passport_criticality(event_id: str, source: str, product_type: str,
                                code: str, update_millis: int, view: str = "latest") -> dict:
    from rivraq.evidence_criticality import inspect_critical_evidence

    if view not in {"latest", "curated"}:
        raise HTTPException(422, detail="Unknown ComCat source view")
    raw, url, acquired, provenance, headers = _comcat_archived_bytes(event_id, curated=view == "curated")
    try:
        return inspect_critical_evidence(raw, url, acquired, provenance, source,
                                         product_type, code, update_millis,
                                         capture_headers=headers)
    except EvidenceError as exc:
        raise HTTPException(422, detail=str(exc)) from exc


@app.get("/api/passport/{event_id}")
def inspect_claim_passport(event_id: str, source: str, product_type: str,
                           code: str, update_millis: int, view: str = "latest",
                           passport_version: int = 2) -> dict:
    _, passport = _selected_product_passport(event_id, view, source, product_type, code, update_millis,
                                             passport_version)
    return passport


@app.get("/api/atlas/{event_id}")
def inspect_evidence_atlas(event_id: str, source: str, product_type: str,
                           code: str, update_millis: int, view: str = 'latest') -> dict:
    if view not in {'latest', 'curated'}:
        raise HTTPException(422, detail='Unknown source view')
    raw, url, clock, provenance, headers = _comcat_archived_bytes(event_id, curated=view == 'curated')
    try:
        return atlas_trace(raw, url, clock, provenance, source, product_type, code, update_millis, headers)
    except EvidenceError as exc:
        raise HTTPException(422, detail=str(exc)) from exc


async def atlas_uploaded_bytes(request: Request) -> bytes:
    return await read_bounded(request, MAX_COMCAT_BYTES, 'Local source file')


@app.post('/api/atlas-file')
def inspect_local_atlas(raw: bytes = Depends(atlas_uploaded_bytes), source: str | None = None,
                        product_type: str | None = None, code: str | None = None,
                        update_millis: int | None = None, bundle: bool = False):
    # Local file bytes are never inserted into the official capture store.
    # The expected query is context derived from the ID, not proof of origin.
    try:
        doc = json.loads(raw)
        identifier = doc.get('id') if isinstance(doc, dict) else None
        if not isinstance(identifier, str) or not EVENT_ID_RE.fullmatch(identifier):
            raise EvidenceError('A valid GeoJSON event identifier is required')
        url = official_query(identifier)
        clock = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
        history = parse_comcat_archive(raw, url, clock, 'user-provided')
        if not history['chains']:
            raise EvidenceError('No inspectable products. Use the legacy whole-event importer for a file without products.')
        chain = next((c for c in history['chains'] if (c['source'], c['type'], c['code']) == (source, product_type, code)), None) if source is not None else history['chains'][0]
        if chain is None:
            raise EvidenceError('Selected product is absent from this local file')
        selected = update_millis if update_millis is not None else chain['versions'][-1]['update_millis']
        trace = atlas_trace(raw, url, clock, 'user-provided', chain['source'], chain['type'], chain['code'], selected)
        if bundle:
            return Response(make_signed_bundle(raw, trace['passport']), media_type='application/zip',
                            headers={'Content-Disposition': f'attachment; filename="rivraq-{identifier}-LOCAL-FILE-passport.zip"', 'Cache-Control': 'no-store'})
        return {'history': history, 'trace': trace, 'scope': 'USER-PROVIDED FILE; publisher origin not authenticated; not persisted as an official capture'}
    except (EvidenceError, ValueError, UnicodeError, RecursionError) as exc:
        raise HTTPException(422, detail=str(exc)) from exc


@app.post("/api/passport/verify")
async def verify_claim_passport(request: Request) -> dict:
    raw = await read_bounded(request, MAX_CAPSULE_BYTES, "Evidence passport ZIP")
    try:
        return verify_signed_bundle(raw, local_public_if_exists())
    except EvidenceError as exc:
        raise HTTPException(422, detail=str(exc)) from exc


def _add_live_history(snapshot: Snapshot, headers: dict[str, str] | None = None) -> tuple[dict, bool]:
    report, added = store_snapshot(snapshot, headers)
    # Compatibility-only in-process mirror. SQLite remains authoritative after
    # a restart; only acquisition source-matched snapshots can be compared.
    with LOCK:
        LIVE[report["event_id"]] = load_snapshots(
            report["event_id"], snapshot.provenance, snapshot.source_url)
    return report, added


@app.post("/api/usgs/fetch")
def fetch_usgs(payload: dict[str, Any] = Depends(capture_payload)) -> dict:
    event_id = payload.get("event_id")
    if not isinstance(event_id, str) or not EVENT_ID_RE.fullmatch(event_id):
        raise HTTPException(422, detail="Use an alphanumeric USGS event ID (3–48 chars)")
    url = "https://earthquake.usgs.gov/fdsnws/event/1/query?" + urlencode({
        "format": "geojson", "eventid": event_id,
    })
    request = UrlRequest(url, headers={
        "Accept": "application/json", "User-Agent": f"RIVRAQ-Research/{__version__} (source-aware local evidence viewer)"
    })
    try:
        raw, headers = _official_response(request, url, timeout=9, max_bytes=MAX_RAW_BYTES)
    except EvidenceError as exc:
        raise HTTPException(502, detail=f"Official USGS source refused: {exc}") from exc
    if len(raw) > MAX_RAW_BYTES:
        raise HTTPException(502, detail="USGS response exceeded 1 MB prototype limit")
    snapshot = Snapshot(raw, url, datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"), "official-api")
    try:
        if parse_event(snapshot)["id"] != event_id:
            raise EvidenceError("Returned event ID differs from the requested event; no response was saved")
        report, changed = _add_live_history(snapshot, headers)
    except EvidenceError as exc:
        raise HTTPException(502, detail=f"USGS response was not a supported event: {exc}") from exc
    return {"kind": "official-live", "new_snapshot": changed, "source_url": url, "report": report,
            "note": "Captured bytes and available HTTP headers survive restarts locally. HTTPS retrieval is not a USGS digital signature."}


@app.post("/api/source/import")
async def import_geojson(request: Request) -> dict:
    raw = await read_bounded(request, MAX_RAW_BYTES, "Imported GeoJSON")
    snapshot = Snapshot(raw=raw, source_url="user-provided://local-import",
                        captured_at=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                        provenance="user-provided")
    try:
        report, changed = _add_live_history(snapshot)
    except EvidenceError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    return {"kind": "user-import", "new_snapshot": changed, "report": report,
            "note": "Imported source provenance is asserted by the user, not verified against USGS."}


@app.get("/api/capsule/demo")
def demo_capsule() -> Response:
    try:
        bundle = build_capsule(DEMO)
    except EvidenceError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    return Response(bundle, media_type="application/zip", headers={
        "Content-Disposition": 'attachment; filename="rivraq-synthetic-evidence.zip"',
        "Cache-Control": "no-store",
    })


@app.get("/api/capsule/curated")
def curated_capsule() -> Response:
    bundle = build_capsule(CURATED)
    return Response(bundle, media_type="application/zip", headers={
        "Content-Disposition": 'attachment; filename="rivraq-real-usgs-capture.zip"',
        "Cache-Control": "no-store",
    })


@app.get("/api/signer/public-key")
def signer_public_key() -> Response:
    raw = local_public_if_exists()
    if raw is None:
        raise HTTPException(404, detail="Export a capsule first to create the local signing identity")
    return Response(raw, media_type="application/x-pem-file", headers={
        "Content-Disposition": 'attachment; filename="rivraq-signer-public.pem"',
        "Cache-Control": "no-store",
    })


@app.get("/api/capsule/live/{event_id}")
def live_capsule(event_id: str) -> Response:
    if not EVENT_ID_RE.fullmatch(event_id):
        raise HTTPException(422, detail="Invalid event ID")
    snapshots = load_snapshots(event_id, "official-api")
    if not snapshots:
        raise HTTPException(404, detail="No captured event with that ID in this local session")
    try:
        bundle = build_capsule(snapshots)
    except EvidenceError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    return Response(bundle, media_type="application/zip", headers={
        "Content-Disposition": 'attachment; filename="rivraq-captured-evidence.zip"',
        "Cache-Control": "no-store",
    })


@app.get("/api/capsule/imported/{event_id}")
def imported_capsule(event_id: str) -> Response:
    if not EVENT_ID_RE.fullmatch(event_id):
        raise HTTPException(422, detail="Invalid event ID")
    snapshots = load_snapshots(event_id, "user-provided", "user-provided://local-import")
    if not snapshots:
        raise HTTPException(404, detail="No user-provided captures for this event")
    return Response(build_capsule(snapshots), media_type="application/zip", headers={
        "Content-Disposition": 'attachment; filename="rivraq-imported-evidence.zip"',
        "Cache-Control": "no-store",
    })


@app.get("/api/captures")
def capture_index() -> dict:
    return {"events": available_events(), "scope": "locally retained captures; not exhaustive USGS history"}


@app.get("/api/captures/{event_id}")
def capture_history(event_id: str, provenance: str = "official-api") -> dict:
    if not EVENT_ID_RE.fullmatch(event_id) or provenance not in {"official-api", "user-provided"}:
        raise HTTPException(422, detail="Invalid event ID or capture provenance")
    snapshots = load_snapshots(event_id, provenance)
    if not snapshots:
        raise HTTPException(404, detail="No locally archived snapshots for this event/source")
    if len({snapshot.source_url for snapshot in snapshots}) != 1:
        raise HTTPException(409, detail="Multiple source URLs; select a source-specific history")
    report = report_for(snapshots)
    report["durable_history"] = {**history_info(event_id, provenance, snapshots[-1].source_url),
                                  "shown_captures": len(snapshots)}
    return report


@app.get("/api/receipt/{kind}/{event_id}")
def source_to_claim_receipt(kind: str, event_id: str) -> Response:
    if not EVENT_ID_RE.fullmatch(event_id) or kind not in {"curated", "demo", "live", "import"}:
        raise HTTPException(422, detail="Invalid event ID or receipt source")
    if kind == "demo":
        snapshots = DEMO if report_for(DEMO)["event_id"] == event_id else []
    elif kind == "curated":
        snapshots = CURATED if report_for(CURATED)["event_id"] == event_id else []
    else:
        snapshots = load_snapshots(event_id, "official-api" if kind == "live" else "user-provided",
                                   None if kind == "live" else "user-provided://local-import")
    if not snapshots:
        raise HTTPException(404, detail="No matching locally preserved source views")
    payload = evidence_receipt(snapshots)
    return Response(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8"),
                    media_type="application/ld+json", headers={
                        "Content-Disposition": 'attachment; filename="rivraq-evidence-lineage.jsonld"',
                        "Cache-Control": "no-store",
                    })


@app.post("/api/verify")
async def verify_uploaded(request: Request) -> dict:
    bundle = await read_bounded(request, MAX_INPUT_BYTES, "Uploaded evidence capsule")
    try:
        return verify_capsule(bundle, trusted_public_pem=local_public_if_exists())
    except EvidenceError as exc:
        raise HTTPException(422, detail=str(exc)) from exc


@app.get("/api/verification-challenge")
def controlled_verification_challenge() -> dict:
    """Reproducible *synthetic* tamper exercise, never USGS attestation."""
    baseline = build_capsule(DEMO)
    verified = verify_capsule(baseline)
    altered = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(baseline)) as source, zipfile.ZipFile(altered, "w") as dest:
        for name in source.namelist():
            original = source.read(name)
            if name == "snapshots/01.geojson":
                # Keep the signed manifest unchanged; alter only a raw evidence
                # member to demonstrate actual SHA-256 mismatch detection.
                original = original + b"\n"
            dest.writestr(name, original)
    failure = "NOT DETECTED"
    try:
        verify_capsule(altered.getvalue())
    except EvidenceError as exc:
        failure = "REJECTED: " + str(exc)
    if not failure.startswith("REJECTED"):
        raise HTTPException(500, detail="Synthetic tamper check did not detect altered evidence")
    return {"fixture": "synthetic, fictional earthquake, not USGS history",
            "original_integrity": verified["integrity"], "tampered_integrity": failure,
            "mutation": "One raw snapshot receives one extra newline; the signed manifest and original SHA-256 are unchanged.",
            "meaning": "Proves local integrity checks reject the altered package, not source authenticity, scientific truth or absolute software security."}
