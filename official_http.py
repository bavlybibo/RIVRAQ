"""Fail-closed HTTP acquisition for exact, canonical USGS source requests.

Used by the separate Phase-2 sampling-frame and research-capture tools.
This module does not prove publisher identity or a USGS digital signature.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from rivraq.science import EvidenceError


RECORDED_HEADERS = ("Date", "ETag", "Last-Modified", "Content-Type")


def validate_local_utc_clock(value: str) -> str:
    """Check a capture-clock string, without claiming it was independently timed."""
    if not isinstance(value, str) or not value or len(value) > 48:
        raise EvidenceError("Local capture clock must be a bounded ISO-8601 UTC string")
    try:
        instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise EvidenceError("Local capture clock must be valid ISO-8601 UTC") from exc
    if instant.tzinfo is None or instant.utcoffset() != timedelta(0):
        raise EvidenceError("Local capture clock must explicitly use UTC")
    return value


class NoRedirect(HTTPRedirectHandler):
    """Never send an automatic follow-up request to a redirect destination."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_exact_json(url: str, *, timeout: int, max_bytes: int,
                     user_agent: str, opener=None) -> tuple[bytes, dict]:
    """Read one exact HTTP 200 response, without redirect or inferred status.

    Optional opener is a test seam. Production always uses a no-redirect
    urllib opener, rather than calling ``urlopen`` which follows redirects.
    """
    if not url.startswith("https://earthquake.usgs.gov/fdsnws/event/1/query?"):
        raise EvidenceError("Official source request must be a canonical USGS HTTPS query")
    if not isinstance(max_bytes, int) or max_bytes <= 0:
        raise EvidenceError("Official response size limit is invalid")
    request = Request(url, headers={"Accept": "application/json", "User-Agent": user_agent})
    actual_opener = opener if opener is not None else build_opener(NoRedirect()).open
    try:
        with actual_opener(request, timeout=timeout) as reply:
            if not hasattr(reply, "geturl") or reply.geturl() != url:
                raise EvidenceError("Redirect refused: official source redirected or URL differs from the exact canonical request")
            status = getattr(reply, "status", None)
            if type(status) is not int or status != 200:
                raise EvidenceError("Official source HTTP 200 status was not positively observed; capture refused")
            headers = getattr(reply, "headers", None)
            captured_headers = {name: str(headers.get(name)) for name in RECORDED_HEADERS
                                if headers is not None and headers.get(name) is not None}
            content_type = captured_headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
            if content_type and content_type not in {"application/json", "application/geo+json",
                                                     "application/geojson"}:
                raise EvidenceError("Official source did not return a JSON Content-Type; capture refused")
            body = reply.read(max_bytes + 1)
    except (HTTPError, URLError, TimeoutError, OSError) as exc:
        raise EvidenceError(f"Official source HTTP acquisition failed ({type(exc).__name__}); no fabricated substitute; no fallback data used") from exc
    if not body or len(body) > max_bytes:
        raise EvidenceError("Official source response is empty or exceeds its byte limit; nothing saved")
    return body, {"status": status, "headers": captured_headers, "effective_url": url,
                  "redirect_followed": False}
