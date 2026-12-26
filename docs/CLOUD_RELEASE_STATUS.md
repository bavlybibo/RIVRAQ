# Browser edition — deployment qualification

The original v0.29 local production release remains unchanged and available through GitHub Releases. The browser adaptation executes the retained Python scientific engine in a dedicated worker, with an ephemeral signing key. Live USGS acquisition remains desktop-only; offline reload is not established.

## Observed status (14 December 2026)

- Local browser adaptation: the development handoff reports 71 matching retained traces, v1–v4 Passport verification and modified-package rejection. These are local observations, not hosted results.
- Public GitHub Actions regression and history secret scan passed. The Chromium gate failed on the English 390px Verify route (primary upload control below the opening viewport); hosted parity step was skipped. See [run 49284074725](https://github.com/bavlybibo/RIVRAQ/actions/runs/49284074725).
- `cloud/runtime-audit.json` records advisories for cryptography 47.0.0. Applicability to the actual WebAssembly build and linked OpenSSL has not been closed. Do not describe this dependency as clean, or publish the browser edition as security-qualified until the findings are resolved or justified with reproducible evidence.
- Cloudflare production build ee26bb3d succeeded. The public URL and unauthenticated smoke checks are recorded below; full hosted round-trip qualification remains open.

## Reproduce a candidate locally

Clone the repository into a directory named `rivraq`, install the pinned requirements and browser QA dependencies, and install Playwright Chromium. From inside `rivraq`, run `python cloud/build.py` to generate the sibling `rivraq-site` directory. The build verifies pinned runtime hashes and requires a fresh output directory. Run `python cloud/serve_qa.py --port 8788 --directory ../rivraq-site` in a separate terminal, then execute `python cloud/check.py http://127.0.0.1:8788 ../parity` against it. See the CI workflow for the exact commands.

## Publication gate

Resolve the browser dependency audit; verify the complete browser matrix and parity; audit the generated asset directory for private records and keys; verify the Cloudflare response headers and fresh unauthenticated user journeys. The current public browser edition is a deployed preview, not a completed security qualification. Before promoting it as fully qualified, close these checks. For a manual deployment, build with `RIVRAQ_WEB_OUTPUT=dist` and then use an authenticated Wrangler session with `npx wrangler@4 deploy --config wrangler.jsonc`. Record the actual URL and commit after verification. Do not assume a workers.dev hostname or claim parity beyond tested functionality.

No paid service or new license is authorized by this document.

## 14 December — browser trust-boundary follow-up

The exact uploaded Pyodide 314.0.8 runtime loads cryptography 47.0.0 with linked OpenSSL 3.6.2 (observed under Node). This is a known-advisory dependency, not a patched release. The application does not use X.509 chain verification, PKCS#7 decryption or CMS/QUIC/TLS through this Python runtime; HTTPS is handled by the browser. Relevant upstream notices include GHSA-537c-gmf6-5ccf, GHSA-m2h6-j472-rp4c, GHSA-g6cj-pr64-35w5, GHSA-jwv3-5hgf-82ww and the OpenSSL 9 June 2026 advisory. General ASN.1 parsing is further restricted at the browser transport boundary: the signer member must be unique, bounded and match the canonical Ed25519 SubjectPublicKeyInfo shape before the shared verification routine receives the original package. This is a scoped mitigation, not an upstream patch or an exhaustive vulnerability review. The local release uses its own dependency pins and remains unchanged.

A fresh asset build with the pinned uploaded runtime completed (19,784,704 asset bytes). A Node-hosted execution of that actual WebAssembly/Python engine against the native Python comparator checked all 71 included product-version traces (maximum numerical difference 3.552713678800501e-15), four externally signed Passport versions (verified, not trusted as the session signer), and two rejected controls (modified source, malformed signer). These are engine-level checks, not a hosted browser acceptance result. The fresh browser test was blocked by the execution environment's loopback browser policy. The layout correction and the revised CI run subsequently passed, as recorded below.

Cloudflare build configuration: root repository directory; build command `python3 -m pip install -r requirements.txt && RIVRAQ_WEB_OUTPUT=dist python3 cloud/build.py`; deploy command `npx wrangler@4 deploy --config wrangler.jsonc`. Use the free plan and only the RIVRAQ repository. Do not deploy the entire uploaded work directory. The output is the allowlisted `dist` tree, not source archives or private research. The Cloudflare configuration has been changed to this output; the local CI default sibling directory is retained.

## Public deployment and observed smoke checks — 14 December 2026

Cloudflare reported a successful Git-connected build `ee26bb3d`, serving [RIVRAQ](https://rivraq.bkyt1145.workers.dev/) from `main`. A separate unauthenticated browser observed all eight routes, Yelizovo's 5.911 km / +2.578 km / +0.694 s descriptive differences, both version selections, the Evidence Frontier, the Withheld-to-Supported claim timeline, the offline outline map and the direct `/verify` route. The evidence ZIP download was initiated; saving and re-importing the file were not supported by that browser automation environment. No full hosted round-trip or hosted offline reload is claimed.

[GitHub Actions run 49290955722](https://github.com/bavlybibo/RIVRAQ/actions/runs/49290955722) passed all 128 layout cases and the 71 browser-engine trace comparisons, with regression and history scan jobs successful. The remaining CI failure occurred at reload on `/verify`, served by the unmodified Python static HTTP server. Cloudflare's direct `/verify` route was observed to work. A loopback-only explicit route server (`cloud/serve_qa.py`) now serves the generated pages in CI without masking unknown-route errors. The revised workflow subsequently passed; the actual results are recorded below. Known dependency advisories and their scoped mitigation remain documented above.

## Successful revised CI run — 14 December 2026

[Run 49294157140](https://github.com/bavlybibo/RIVRAQ/actions/runs/49294157140), commit `a1fe46b1a0f4a6706708d98ec03df5bc830fd9b3`: regression, secrets and Chromium jobs all concluded success. Actual browser checks reported 128 responsive cases with zero failures, 71 matching traces (max absolute numeric difference 3.552713678800501e-15), Passport versions 1–4, successful in-tab offline verification and rejection of altered packages, signing identity rotation on reload, 74 observed browser requests and zero application-data requests in the tested flow. Observed cold/warm initialization was 2663/2531 ms on that CI runner. Offline reload required network. This run used a loopback asset server, not Cloudflare. The later README and status-document updates do not modify the tested runtime. The public browser file round-trip and dependency advisory closure remain separate open gates.

## Fresh deployed-browser smoke check — 26 December 2026

The public Cloudflare application loaded its browser analysis engine and displayed the archived Yelizovo origin comparison: 5.911 km published-point separation, +2.578 km depth-estimate difference and +0.694 s origin-time difference. Switching to the first included origin version showed that no earlier version is available and withheld separation; the Evidence Frontier and Claim Stability Timeline displayed scoped verdicts. The Arabic interface and direct Verify route were also observed. Clicking Download evidence ZIP produced a browser download event, but the browser automation did not expose a usable saved-file path, so re-import and verification of that downloaded file were not completed. This is a fresh, limited interactive smoke check, not a full hosted round-trip, physical-device review, independent scientific review or closure of dependency advisories.
