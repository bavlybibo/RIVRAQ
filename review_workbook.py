"""Offline, source-only review workbook; never import the Claim Engine.

This is an aid to human annotation, not a report of engine predictions,
independent human reviews, source authenticity or earthquake movement.
All displayed scientific values are copied from parsed, retained source
product objects already checked by the caller against their source bytes.
"""

from __future__ import annotations

from collections import defaultdict
from html import escape
from pathlib import Path

from rivraq.science import EvidenceError


QUESTIONS = {
    "raw_body_integrity": "Do the retained original bytes match their recorded local SHA-256?",
    "same_product_revision": "Is an earlier included version of this exact source/type/code present?",
    "tracked_property_revision": "Do the source-reported product properties differ across these versions?",
    "origin_estimate_revision": "For an origin product, is a numeric/time estimate change directly comparable?",
    "reconstructed_whole_event_history": "Is an earlier complete event response independently retained?",
    "statistically_significant_relocation": "Are appropriate location uncertainty and a valid significance test present?",
    "upstream_publisher_authentication": "Is publisher-issued, independently verifiable source attestation retained?",
    "linked_product_contents_analysed": "Were actual linked product files saved and scientifically inspected?",
}


_CSS = """
:root{font-family:Inter,system-ui,-apple-system,Segoe UI,sans-serif;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 95% 0%,#24334a,#0b1324 55%);color:#f5f6ff;line-height:1.55}
main{max-width:1120px;margin:0 auto;padding:clamp(16px,4vw,46px)}
header{padding:22px 0 28px;border-bottom:1px solid #53677c6b}h1{font-size:clamp(31px,5vw,54px);letter-spacing:-.05em;line-height:1.1;margin:12px 0}
h2{font-size:24px;letter-spacing:-.02em;margin:6px 0 12px}h3{font-size:15px;margin:0 0 10px}
p{margin:8px 0;color:#d1deea;max-width:90ch}a{color:#bce8f4;text-underline-offset:3px}a:focus-visible,summary:focus-visible{outline:3px solid #ffce96;outline-offset:4px}
.kicker{font-size:11px;font-weight:800;letter-spacing:.14em;color:#c7eadc;text-transform:uppercase}
.warning{background:#302b2d;border:1px solid #bba06e;border-radius:14px;padding:15px 19px;margin:22px 0;color:#ffe9d0}
.warning strong{display:block;color:#ffe2a4}.warning p{color:#f2dfcd;font-size:13px}
.meta{display:flex;flex-wrap:wrap;gap:9px;margin-top:16px}.meta span{border-radius:99px;border:1px solid #75899c;padding:5px 11px;color:#c7d7eb;font-size:12px}
nav{display:flex;gap:9px;flex-wrap:wrap;margin:16px 0 24px}nav a{border:1px solid #718ca3;border-radius:9px;padding:8px 12px;background:#162b41;text-decoration:none;font-size:12px}
article{border:1px solid #617a92;border-radius:19px;background:#142338ec;margin:22px 0;padding:clamp(15px,2.5vw,27px);box-shadow:0 18px 50px #030a1590;overflow-wrap:anywhere}
.event-label{font-size:11px;color:#a9d9cc;font-weight:800;letter-spacing:.09em}.identity{display:flex;gap:12px;flex-wrap:wrap;color:#d5e0ed;font-size:12px;margin-bottom:12px}
.identity span{border:1px solid #577086;border-radius:7px;padding:5px 8px}.identity code{color:#e9d6a9}
code{font-size:.92em;color:#d7f0e7;overflow-wrap:anywhere}.source-links{display:flex;flex-wrap:wrap;gap:15px;font-size:13px;margin:16px 0}
.evidence-note{background:#202f41;border-inline-start:3px solid #bcd5bb;border-radius:6px;padding:11px 14px;font-size:12px;color:#d3e5e8}
.table-wrap{max-width:100%;overflow-x:auto;scrollbar-width:thin;scrollbar-color:#879cb5 #19263a;border-radius:11px;border:1px solid #587187;margin:14px 0 17px}
table{border-collapse:collapse;width:100%;min-width:470px;text-align:start;font-size:13px}caption{text-align:start;padding:12px 14px;background:#263a52;color:#dcecf5;font-weight:760}
th,td{border-bottom:1px solid #5470876b;padding:12px 14px;vertical-align:top;overflow-wrap:anywhere}th{font-size:12px;color:#c5e7df;text-align:start;background:#263950}
tbody th{background:#1c3046;color:#e6f2f6;font-weight:700;width:26%}td{color:#e2e8f3;width:37%}tr:last-child th,tr:last-child td{border-bottom:0}
.missing{font-style:italic;color:#ddba9b}.no-prior{padding:13px;background:#332c36;border-radius:9px;color:#f5d5ba;font-size:13px}
details{border-top:1px solid #5e7588;padding-top:14px;margin-top:16px}summary{cursor:pointer;color:#d8f2e8;font-weight:730;min-height:42px}
.cases{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;padding:0;list-style:none}
.cases li{border:1px solid #5d7386;border-radius:10px;padding:13px;background:#1a2d42;min-width:0}
.cases code{display:block;font-size:11px;margin:5px 0 7px;color:#b4deed}.cases p{font-size:12px;margin:5px 0}
footer{border-top:1px solid #4d6379;margin:35px 0 0;padding-top:20px;color:#aebfd5;font-size:12px}
@media(max-width:650px){.cases{grid-template-columns:1fr}.identity{gap:6px}.identity span{width:100%}main{padding:15px}article{padding:15px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}
"""


def _value(value: object, *, present: bool) -> str:
    if not present:
        return '<span class="missing">not present / غير موجود</span>'
    if value is None:
        return '<span class="missing">null (present) / فارغ صراحةً</span>'
    return "<code>" + escape(str(value), quote=True) + "</code>"


def _properties_table(older: dict | None, selected: dict) -> str:
    older_props = older["reported_properties"] if older else {}
    selected_props = selected["reported_properties"]
    if not isinstance(selected_props, dict) or not isinstance(older_props, dict):
        raise EvidenceError("Source product property objects are unavailable")
    fields = sorted(set(older_props) | set(selected_props))
    if not fields:
        fields = ["(no source-reported properties)"]
    rows = []
    for field in fields:
        before = (_value(older_props.get(field), present=field in older_props) if older
                  else '<span class="missing">no earlier included product</span>')
        after = _value(selected_props.get(field), present=field in selected_props)
        rows.append(f'<tr><th scope="row">{escape(field, quote=True)}</th><td>{before}</td><td>{after}</td></tr>')
    return ("<div class=\"table-wrap\" role=\"region\" tabindex=\"0\" aria-label=\"Product source properties table\">"
            "<table><caption>Original source-reported product properties · خصائص المصدر كما وردت</caption>"
            "<thead><tr><th scope=\"col\">Field</th><th scope=\"col\">Earlier included version</th>"
            "<th scope=\"col\">Selected version</th></tr></thead><tbody>"
            + "".join(rows) + "</tbody></table></div>")


def render_review_workbook(rows: list[dict], events: list[dict], *, selection_sha256: str,
                           frame_grade: str) -> bytes:
    """Render a deterministic, read-only HTML from preserved source alone.

    Call only after acquisition has been verified. The engine and reviewer
    labels never enter this function; its output has no JavaScript or network
    dependencies. All source-provided strings are HTML-escaped.
    """
    if not rows or not events or not isinstance(selection_sha256, str):
        raise EvidenceError("Source-only workbook requires verified frozen cases")
    if frame_grade not in {"RECORDED_OFFICIAL_HTTPS_HTTP_200_LOCALLY_UNATTESTED",
                           "USER_SUPPLIED_UNVERIFIED_FRAME"}:
        raise EvidenceError("Unknown prospective sampling-frame provenance grade")
    grade_label = ("LOCALLY RECORDED HTTP 200 FRAME · PUBLISHER IDENTITY UNATTESTED"
                   if frame_grade == "RECORDED_OFFICIAL_HTTPS_HTTP_200_LOCALLY_UNATTESTED"
                   else "PRACTICE ONLY · USER-SUPPLIED UNVERIFIED SAMPLING FRAME")
    by_event = {event["event_id"]: event for event in events}
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["event_id"]].append(row)
    if len(grouped) != len(by_event):
        raise EvidenceError("Review workbook event inventory disagrees with captured corpus")
    chunks = []
    nav = []
    with_prior = 0
    for index, event_id in enumerate(grouped, start=1):
        if event_id not in by_event:
            raise EvidenceError("Review workbook references an uncaptured event")
        event = by_event[event_id]
        event_rows = grouped[event_id]
        first = event_rows[0]
        identity = (first["source"], first["product_type"], first["code"])
        if (len(event_rows) != len(QUESTIONS)
            or {row["claim_id"] for row in event_rows} != set(QUESTIONS)
            or any((row["source"], row["product_type"], row["code"], row["update_millis"])
                   != (*identity, first["update_millis"]) for row in event_rows)):
            raise EvidenceError("Review workbook requires the exact same selected product across all eight claims")
        chain = next((candidate for candidate in event["parsed"]["chains"]
                      if (candidate["source"], candidate["type"], candidate["code"]) == identity), None)
        if chain is None:
            raise EvidenceError("Review workbook cannot resolve the chosen original product")
        versions = chain["versions"]
        selected_index = next((i for i, version in enumerate(versions)
                               if version["update_millis"] == first["update_millis"]), None)
        if selected_index is None:
            raise EvidenceError("Review workbook cannot resolve the selected source version")
        selected = versions[selected_index]
        older = versions[selected_index-1] if selected_index else None
        with_prior += bool(older)
        if (selected["source_json_pointer"] != first["source_json_pointer"]
            or (older["source_json_pointer"] if older else "") != first["earlier_json_pointer"]
            or first["source_sha256"] != event["raw_sha256"]):
            raise EvidenceError("Review workbook source pointer or raw digest disagrees with retained bytes")
        raw_file = event["raw_file"]
        if not isinstance(raw_file, str) or Path(raw_file).name != raw_file:
            raise EvidenceError("Review workbook raw path must be a safe filename")
        if (not isinstance(event["source_url"], str)
            or not event["source_url"].startswith("https://earthquake.usgs.gov/fdsnws/event/1/query?")):
            raise EvidenceError("Review workbook must link only to a canonical official source query")
        nav.append(f'<a href="#event-{index}">{escape(event_id, quote=True)}</a>')
        prompts = "".join(
            '<li><strong>' + escape(row["claim_id"], quote=True) + '</strong>'
            '<code>Case ID: ' + escape(row["case_id"], quote=True) + '</code>'
            '<p>' + escape(QUESTIONS[row["claim_id"]]) + '</p></li>'
            for row in event_rows)
        chunks.append(
            f'<article id="event-{index}" aria-labelledby="event-title-{index}">'
            f'<span class="event-label">EVENT {index:02d} / {len(grouped):02d} · ORIGINAL SOURCE VALUES ONLY</span>'
            f'<h2 id="event-title-{index}">{escape(event_id, quote=True)}</h2>'
            '<div class="identity">'
            f'<span>source: <code>{escape(identity[0], quote=True)}</code></span>'
            f'<span>type: <code>{escape(identity[1], quote=True)}</code></span>'
            f'<span>code: <code>{escape(identity[2], quote=True)}</code></span>'
            f'<span>selected update ms: <code>{selected["update_millis"]}</code></span>'
            f'<span>selected status: <code>{escape(selected["status"], quote=True)}</code></span>'
            f'<span>earlier update ms: <code>{older["update_millis"] if older else "not included"}</code></span>'
            f'<span>earlier status: <code>{escape(older["status"], quote=True) if older else "not included"}</code></span>'
            '</div>'
            f'<p>Original raw SHA-256: <code>{escape(event["raw_sha256"])}</code></p>'
            f'<p>Selected JSON pointer: <code>{escape(selected["source_json_pointer"], quote=True)}</code></p>'
            f'<p>Earlier included JSON pointer: <code>{escape(older["source_json_pointer"] if older else "(none in retained response)", quote=True)}</code></p>'
            '<div class="source-links">'
            f'<a href="../captures/{escape(raw_file, quote=True)}" download>Open retained original GeoJSON ↗</a>'
            f'<a href="{escape(event["source_url"], quote=True)}" target="_blank" rel="noopener noreferrer">USGS source query (online, optional) ↗</a>'
            '</div>'
            '<p class="evidence-note">The two columns show source values, not a computed difference or a model verdict. '
            'Product version history is not a complete old event-state archive. '
            'الجدول من المصدر، وليس حكم المحرك أو تاريخًا كاملًا للحدث.</p>'
            + _properties_table(older, selected)
            + '<details><summary>Eight review questions &amp; case IDs · أسئلة التقييم الثمانية</summary>'
            + '<ul class="cases">' + prompts + '</ul></details></article>')
    html = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
        'style-src \'unsafe-inline\'; img-src \'none\'; connect-src \'none\'; form-action \'none\'">'
        '<title>RIVRAQ · Independent source-only review workbook</title>'
        '<style>' + _CSS + '</style></head><body><main>'
        '<header><span class="kicker">RIVRAQ / HUMAN SOURCE REVIEW · NOT AN ENGINE VERDICT</span>'
        '<h1>Read the evidence first.</h1>'
        '<p>Independent reviewers inspect one selected ComCat product per event, its earlier included '
        'version when present, and the exact saved response. The engine never supplies classifications here.</p>'
        '<p lang="ar" dir="rtl">راجع المصدر الأصلي والنسخة السابقة أولًا. لا توجد إجابات تلقائية هنا؛ '
        'سجّل قرارك بشكل مستقل في ملف CSV المخصص لك.</p>'
        '<div class="meta">'
        f'<span>Frame grade: {escape(grade_label)}</span>'
        f'<span>Event clusters: {len(grouped)}</span><span>Claim rows: {len(rows)}</span>'
        f'<span>Selected products with earlier included version: {with_prior}</span>'
        f'<span>First included versions: {len(grouped) - with_prior}</span>'
        f'<span>Selection SHA-256: <code>{escape(selection_sha256, quote=True)}</code></span>'
        '</div></header>'
        '<section class="warning"><strong>Reviewer blinding boundary · حدود المراجعة</strong>'
        '<p>Do not open the RIVRAQ Passport or engine results before submitting your locked annotations. '
        'No grades, answers, synthetic substitute source records or reviewer decisions are stored in this HTML. '
        'Use the accompanying reviewer-a.csv or reviewer-b.csv, not this page, to record judgments. '
        'Local hashes do not authenticate USGS as the original publisher.</p>'
        '<p>Independent byte check: Linux: <code>sha256sum ../captures/FILENAME</code> · '
        'macOS: <code>shasum -a 256 ../captures/FILENAME</code> · '
        'Windows PowerShell: <code>Get-FileHash ..\\captures\\FILENAME -Algorithm SHA256</code>. '
        'Replace FILENAME with the source file linked under the event, then compare its hash.</p></section>'
        '<nav aria-label="Choose event / اختار الحدث">' + "".join(nav) + '</nav>'
        + "".join(chunks)
        + '<footer>OFFLINE REVIEW AID · source-only, read-only · Does not prove scientific accuracy, '
        'source origin, reviewer independence or any external benchmark result.</footer>'
        '</main></body></html>')
    return html.encode("utf-8")
