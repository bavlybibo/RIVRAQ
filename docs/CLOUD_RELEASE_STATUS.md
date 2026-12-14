# Browser edition — deployment qualification

The original v0.29 local production release remains unchanged and available through GitHub Releases. The browser adaptation executes the retained Python scientific engine in a dedicated worker, with an ephemeral signing key. Live USGS acquisition remains desktop-only; offline reload is not established.

## Observed status (14 December 2026)

- Local browser adaptation: the development handoff reports 71 matching retained traces, v1–v4 Passport verification and modified-package rejection. These are local observations, not hosted results.
- Public GitHub Actions regression and history secret scan passed. The Chromium gate failed on the English 390px Verify route (primary upload control below the opening viewport); hosted parity step was skipped. See [run 49284074725](https://github.com/bavlybibo/RIVRAQ/actions/runs/49284074725).
- `cloud/runtime-audit.json` records advisories for cryptography 47.0.0. Applicability to the actual WebAssembly build and linked OpenSSL has not been closed. Do not describe this dependency as clean, or publish the browser edition as security-qualified until the findings are resolved or justified with reproducible evidence.
- Cloudflare production deployment and unauthenticated public verification are not established.

## Reproduce a candidate locally

Clone the repository into a directory named `rivraq`, install the pinned requirements and browser QA dependencies, and install Playwright Chromium. From inside `rivraq`, run `python cloud/build.py` to generate the sibling `rivraq-site` directory. The build verifies pinned runtime hashes and requires a fresh output directory. Run a local HTTP server for that asset directory, then execute `python cloud/check.py http://127.0.0.1:8788 ../parity` against it. See the CI workflow for the exact commands.

## Publication gate

Resolve the browser dependency audit; verify the complete browser matrix and parity; audit the generated asset directory for private records and keys; verify the Cloudflare response headers and fresh unauthenticated user journeys. Only then use the authenticated Wrangler session to deploy with `npx wrangler@4 deploy --config wrangler.jsonc`. Record the actual URL and commit after verification. Do not assume a workers.dev hostname or claim parity beyond tested functionality.

No paid service or new license is authorized by this document.
