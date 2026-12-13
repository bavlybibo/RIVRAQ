# Vendored MapLibre sanitizer correction

## Confirmed problem and scope

The exact-version OSV query on 13 December 2026 identified
`GHSA-jrc7-96c5-q579` / `CVE-2026-85061` for bundled MapLibre GL JS 5.21.1.
The [reviewed advisory](https://github.com/advisories/GHSA-jrc7-96c5-q579)
describes adjacent unsafe HTML attributes surviving the attribution sanitizer;
5.x is patched in **5.24.1**. RIVRAQ accepts external map-style attributions,
so this is a release-blocking dependency defect, despite popup strings using
safe DOM text and the separate npm test graph reporting no vulnerabilities.

The smallest correction is the patched 5.x UMD JS/CSS/license distribution,
not a major-version/API migration or a new map framework. No scientific input,
engine, signature format or evaluation protocol changes. Preserve the initial
OSV result as failed evidence rather than relabelling it clean.

## Acceptance and provenance

Download the exact npm 5.24.1 package; preserve registry metadata and its
original tarball hash outside source, verify registry SHA-512 integrity, and
extract only the known JS/CSS/license members. Record local asset SHA-256 and
version in the vendor source receipt. This is local package integrity, not
independent developer authentication. BSD notice remains in the distribution.

Regression: render an explicitly synthetic map source attribution containing
adjacent event-handler attributes in actual Chromium. Its sentinel text must
be rendered, both unsafe attributes absent from the DOM, and no probe script
run. Inspect attributes as well as execution so CSP cannot conceal a sanitizer
failure. Repeat actual provider maps, keyboard, fallback/lifecycle, all browser
layouts and extracted release tests. The final OSV lookup must no longer flag
this exact version; that is not an exhaustive embedded-transitive audit or a
security certification. Final results are in the delivery dependency report.
