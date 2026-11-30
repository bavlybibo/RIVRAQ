# RIVRAQ — Scientific Research & Engineering Master Record

**Version:** 0.2.0 (append-only implementation updates below) · **As of:** 29 November 2026 · **Target:** GenHacks 2026 (Open track candidate) · **Stage:** working bounded prototype, *not* field-validated forensic infrastructure.

> **Project identity:** RIVRAQ is wholly independent of earlier INSIDR/INSIDR Lens and ClaimLab projects or teams. Its premise is new: **continuity of mutable, source-aware scientific evidence when networks or original web views disappear**. Do not copy the previous projects' workflow, brand, concept or technical claims.

## 1. The problem, user and thesis

A researcher cites a scientific event page at time T1. At T2 that page shows an updated magnitude or location. At T3 the network is unavailable or the earlier response has vanished. A screenshot can be edited, current API JSON does not reconstruct all unseen historical revisions, and a signed ZIP proves no more than the identity of whoever signed it. **What remains verifiable, and what must be marked unknown?**

**Proposed product:** A small offline-first research workbench that (1) preserves original exact USGS event-response bytes; (2) displays a readable source and uncertainty passport; (3) compares only *actually observed* captures of the same event; (4) issues a self-contained Ed25519-signed evidence capsule; (5) verifies raw-byte hashes, signature and recomputed scientific interpretation without internet; and (6) separately distinguishes signature validity, signer identity/trust, and upstream publisher authenticity.

**Hypothesis, not an established result:** This integrated, explicit-trust, scientific-withholding workflow will reduce false claims when users reason about mutable public records. The cryptography, GeoJSON and magnitude equations are prior art, not novel inventions. We must test usability and scientific discipline before claiming it outperforms existing tools.

**Primary users:** researchers, fact-checkers, scientific-data journalists, civil society monitors and educators. **Not** emergency responders making real-time life-safety decisions. No forecasts, early warnings, losses, engineering judgments or new physical earthquake models are provided.

## 2. Sources and their concrete technical implications

The following are primary standards, official documentation and/or original scientific work; source use does **not** imply USGS or IETF endorsement of RIVRAQ.

| Source | Evidence | Implementation boundary |
| --- | --- | --- |
| [USGS FDSN event web service](https://earthquake.usgs.gov/fdsnws/event/1/) | Official `eventid` / `format=geojson` service | Validate ID; request exact event; a failed request returns an error, never synthesized data. |
| [USGS GeoJSON](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php) | `geometry.coordinates=[lon,lat,depth km]`; `properties.time`/`updated` use Unix milliseconds; uncertainty fields | Strict units, source-type validation, preserve original bytes and nulls. |
| [Why USGS updates magnitudes](https://www.usgs.gov/faqs/whywhen-does-usgs-update-magnitude-earthquake) | Early estimates refined when more stations and processing are available | A changed estimate is not a changed physical event; same view is not a full revision archive. |
| [Why agencies report differing magnitudes](https://www.usgs.gov/faqs/why-do-usgs-earthquake-magnitudes-differ-those-published-other-agencies) | Approx. 0.2–0.3 magnitude-unit differences can reflect estimation uncertainty; methods differ | Do not mark 0.2 difference as statistically significant without error model. |
| [USGS magnitude types](https://www.usgs.gov/programs/earthquake-hazards/magnitude-types) and [magnitude, energy and intensity](https://www.usgs.gov/programs/earthquake-hazards/earthquake-magnitude-energy-release-and-shaking-intensity) | Magnitude type controls comparison; energy is distinct from shaking | Only same recognized Mw-family method is permitted the conditional approximate energy ratio. |
| [ComCat product versions](https://earthquake.usgs.gov/data/catalog/products.php) | Source/type/code/update-time keys represent versions of catalogue products | Event-level `updated` is NOT a reconstructible list of all past event views. Future product timeline is separate research. |
| [RFC 8032](https://www.rfc-editor.org/rfc/rfc8032) | Ed25519 signatures | Sign exact manifest bytes, verify with Ed25519 public key. |
| [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785) | JSON Canonicalization Scheme | Our simple sorted-key manifest is **not** RFC 8785/JCS compliant; never call it JCS. |
| [GeographicLib by Karney](https://geographiclib.sourceforge.io/) | High-quality ellipsoidal geodesics | Future WGS84 upgrade. Current model deliberately uses spherical Haversine only. |
| [Sigstore documentation](https://docs.sigstore.dev/about/overview/) | Existing signature bundles and verification | Never claim signatures or offline bundles are a world-first discovery. |
| [W3C PROV-O](https://www.w3.org/TR/prov-o/) | Entity/activity/agent provenance vocabulary | Future standard multi-contributor provenance graph; not implemented. |
| [GenHacks overview](https://genhacks-open.devpost.com/) and [official rules](https://genhacks-open.devpost.com/rules) | Student competition; Open track, presentation and project requirements | Produce real new competition-window code, repository, public ≤3-min video and rule-compliant submission. |

### Raw observed evidence, not illustrations

See [`../data/README.md`](../data/README.md) for exact acquisition URL, byte lengths, SHA-256 and time attribution. The actual saved USGS event source `us6000ue97` reported **M5.0 mww**, `2026-11-29T04:17:11.625Z`, coordinates **26.3381°N / 127.3433°E**, depth **38.294 km**, review status `reviewed`. Both `horizontalError` and `depthError` were **null**. The archive has **one** captured source view, thus **zero demonstrated real historical revisions**. The actual official HTTPS response bytes were preserved, but the original HTTP headers were not; no publisher-issued digital signature exists in our package. Its displayed origin label is “REAL USGS SOURCE · SAVED” rather than “cryptographically USGS-certified”. A separate real 4.5+ rolling-week feed contained **86 features** at capture; it is an archived input for a future, separately designed cohort study, *not* an unbiased global sample.

**First real descriptive quality result:** A reproducible audit of the **86 saved, distinct** source feed features finds **86/86 missing `horizontalError`** and **86/86 missing `depthError`**, with no missing `mag`, `magType`, `time`, `updated` or `status`. Magnitude method counts: `mb` **62**, `mww` **21**, `mw` **2**, `mwr` **1**; event magnitudes in this saved 4.5+ feed span **4.5–6.7**; all 86 source `status` entries were `reviewed`. This is evidence **about this particular saved USGS rolling-week extract**, not the global population. The program now computes these values from archived bytes in `data_quality.py` and renders them in a dedicated UI audit; independent tests pin the raw source SHA-256 and exact counts. The fact that all two uncertainty fields are null in this particular feed concretely motivates RIVRAQ's “unknown rather than fabricated confidence interval” design.

### Controlled synthetic evidence

Only the explicit **RIVRAQ-SYNTHETIC-001** fixture illustrates two snapshots. They represent a fictional event and fictional revisions: magnitude **5.6→5.8** of equal `mw` type, depth **12.0→13.5 km** and a ~**0.5201015 km** computed lateral displacement. This fixture **must not enter scientific findings or source-validation success claims** as though it were an actual USGS event.

## 3. Data model, identity, collection and missingness

**Grain:** one `Snapshot` = the exact response bytes of **one** event at **one** observed acquisition, with source URL, acquisition category and timestamp. `Snapshot` ≠ a timeless canonical event ≠ the publisher's comprehensive revision history. `report_for()` compares only snapshots with equal stable event ID, and supports 1–8 observed snapshots. The in-memory live history de-duplicates identical raw bytes and persists only for the local process lifetime; this is disclosed in the product.

**Three different clocks** must remain separate: `properties.time` = physical event time; `properties.updated` = latest source catalogue update time on this view; `captured_at` = local capture clock. First two are Unix *milliseconds* UTC. The saved-file `captured_at` was reconstructed from filesystem write mtime; it is **not an authenticated upstream timestamp**. A later acquisition does not prove a chronologically later USGS product revision, and our engine explicitly warns if source `updated` does not increase.

**Input constraints:** GeoJSON `Feature` with `Point`, stable event ID, at least lon/lat/depth array, finite coordinates inside valid ranges, optional finite depth/magnitude/errors, non-negative uncertainties, positive valid epoch-ms source clocks, raw size ≤1 MB, magnitude inside guarded application input range [−5,15] (input-safety bound, **not** physical theorem). Longitude and latitude are **degrees**, depth **km**, time **UTC**, magnitudes are dimensionless log scales. Missing values are `null`, not zero. Malformed entries cause errors. Imported JSON is labelled `USER-IMPORTED`; origin remains unverified.

**Source precedence:** No missing `horizontalError`, `depthError`, magnitude method or timestamp is filled using arbitrary outside averages. `reviewed` is displayed as source-reported status only; the app does not independently review the earthquake. Neither a status nor a source URL is cryptographic upstream proof.

## 4. Mathematics: implemented contract and guarded inference

### 4.1 Original byte identity and signed archive

Let \(B_i\) be the **exact** captured raw bytes (no JSON reserialization). A member hash is

\[
h_i=\mathrm{SHA256}(B_i).
\]

The manifest \(M\) contains each member `name`, `sha256`, source URL, local capture timestamp, acquisition classification, event ID and a recomputable bounded comparison. Its **v0.1 custom** exact serialization is

\[
C(M)=\mathrm{UTF8}(\mathrm{JSON}(M; \mathrm{sort\ keys},\ \mathrm{compact},\ \mathrm{no\ NaN})).
\]

This is deliberately **not RFC 8785 JCS**; other-language implementations must follow our exact byte encoding or verify the *stored* bytes without reserialization. The local key signs:

\[
\sigma=\mathrm{Ed25519.Sign}_{sk}(C(M)),\qquad
\mathrm{Ed25519.Verify}_{pk}(C(M),\sigma)\in\{0,1\}.
\]

The verifier (i) checks ZIP shape and size bounds, (ii) verifies manifest signature, (iii) checks all raw hashes, (iv) reparses raw GeoJSON and recalculates comparisons and (v) optionally pins an independently provided expected signer public key. **Dangerous logical fallacy:** anybody can create a new keypair and self-sign another ZIP; internal signature validity alone never proves trusted signer or USGS origin. On the exporting machine an identity file is generated **outside the project ZIP** in an OS user-data directory. Ed25519 is provided by a maintained crypto library, not a homemade algorithm.

### 4.2 Surface displacement

For coordinates in radians, \(\Delta\phi=\phi_2-\phi_1\), \(\Delta\lambda=\lambda_2-\lambda_1\):

\[
a=\sin^2\left(\frac{\Delta\phi}{2}\right)+\cos\phi_1\cos\phi_2\sin^2\left(\frac{\Delta\lambda}{2}\right),
\quad d=2R\arcsin\left(\sqrt{\max(0,\min(1,a))}\right)
\]

with mean spherical Earth radius \(R=6371.0088\ \mathrm{km}\). This is an **approximation to** surface displacement, **not** a full WGS84 geodesic or earthquake rupture-length estimation. Numeric clamping avoids asin invalid-domain behavior; tests cover zero distance, dateline crossing, the antipodal case and plausible fixture. No location significance or confidence interval is inferred from simple point distance; in particular, source `horizontalError` fields may refer to method-specific definitions and may be correlated.

### 4.3 Magnitude and approximate energy ratio

\[
\Delta M=M_2-M_1,\qquad \frac{E_2}{E_1}\approx10^{1.5\Delta M}.
\]

Only if **both magnitudes exist**, and `magType` is the **same** among recognised moment-magnitude tags `{mw,mww,mwc,mwb,mwr,mwp}`, does v0.1 expose the ratio. In all other cases: **WITHHELD**. For the fictional example \(\Delta M=0.2\), ratio \(10^{0.3}=1.99526231497\). This ratio compares **estimates of total seismic energy** under an approximation, NOT two independently measured actual releases by the same event and NOT intensity, tsunami risk, population exposure, structural loss, casualty estimate or an instruction to respond. A recalculation of historical magnitude does **not** mean the physical event intensified later.

**Error propagation research extension — NOT implemented:** Suppose upstream supplies calibrated magnitude standard deviations \(\sigma_1,\sigma_2\) and covariance \(c\) (the two estimates usually share observations). Then

\[
\mathrm{Var}(\Delta M)=\sigma_1^2+\sigma_2^2-2c,\quad
Y=\log_{10}(E_2/E_1)=1.5\Delta M,\quad
\mathrm{Var}(Y)=2.25\,\mathrm{Var}(\Delta M).
\]

Under a justified approximate normal model, a two-sided interval would be \([10^{\mu_Y-z\sigma_Y},10^{\mu_Y+z\sigma_Y}]\). **Do not calculate** this from missing uncertainties or substitute `horizontalError`/`depthError` for magnitude uncertainty; covariance and magnitude-method calibration matter. This research could become a genuine step forward if validated against authoritative ComCat product metadata and well-characterized errors. There is currently **no confidence interval in the product**.

### 4.4 Depth revision and difference count

\[\Delta z=z_2-z_1\quad\mathrm{km}\] when both depths are present; otherwise withheld. An updated hypocentral-depth estimate is not evidence of a physical depth change. `changed_fields` is a literal number of changed tracked raw-value fields, **not** quality, significance, reliability, completeness or damage score.

## 5. Qualitative data-quality and threat matrix

| Risk | Observed/current behavior | Future validity requirement |
| --- | --- | --- |
| Genuine source history missing | Only one real event snapshot; comparison = null | Capture a real event twice at different source update times and preserve both raw responses. |
| Missing geographic uncertainties | Both real-event `horizontalError` and `depthError` null | Display UNKNOWN, withhold relocation/depth significance. |
| Magnitude methods may differ | Reject approximate energy ratio for different/non-Mw type | Join authoritative magnitude-method errors, not ad-hoc numeric threshold. |
| Self-signed replacement ZIP | Signature may be valid for attacker key | Independently pin expected signer public key fingerprint; **still** no upstream publisher guarantee. |
| Source HTTPS capture | TLS gives operational channel security, not portable signed response | Publisher-issued attestation or independently witnessed signed capture. |
| HTTP unavailable | 503 with no fake fallback | Failure-rate/latency study of the official API. |
| Imported data | Arbitrary source string/content | Separate unverified provenance label; never auto-upgrade to official. |
| Styled coordinate image (v0.1, retired) | Merely schematic SVG from lat/lon | v0.2 uses genuine Natural Earth land polygons; still don't claim DEM, waveforms or hazard information. |
| Synthetic two-version visualization | Explicitly fictional | Never report as observed USGS historical trend. |
| Local memory and user clock | Session disappears on restart; clock untrusted | Durable append-only ledger, trusted external clock and replay tests. |
| One chosen event + one week feed | Nonrepresentative | Predefine cohort, completeness/missingness and selection process. |

**Attacks tested:** modified raw bytes, changed manifest, corrupt Ed25519 signature, untrusted self-signer, extra ZIP member, overlong inputs, nonfinite numbers, invalid coordinates and misleading timestamp order. **Not solved:** source-server compromise, malicious machine, compromised key, timestamp spoofing, key revocation, source impersonation over a trusted route, cross-organization trust, formal crypto audit and robust statistical uncertainty significance. No “forensic-grade” claim.

## 6. Falsifiable evaluation experiments

These are **registered project hypotheses**, not claims of finished studies. Record counts, denominators, source IDs, environment and failures transparently; no extrapolation from synthetic tests to population-scale reliability.

**H1, tamper detection:** Create predefined attack categories; alter bytes of independent test capsules, keeping unaltered signed controls. Measure

\[
\mathrm{DetectionRate}=\frac{\#\mathrm{modified\ capsules\ rejected}}{\#\mathrm{modified\ capsules\ tested}},\quad
\mathrm{FalseRejectRate}=\frac{\#\mathrm{valid\ capsules\ rejected}}{\#\mathrm{valid\ capsules\ tested}}.
\]

Report observed numerators, denominators and attack constraints; the current unit tests are **not** a powered independent security evaluation.

**H2, calibrating trust understanding:** Randomly allocate real human testers to reading plain JSON/ZIP versus the RIVRAQ Evidence Passport. Ask separately: “Is the signature mathematically valid?”, “Is this signer pre-trusted?” and “Has the USGS cryptographically authenticated the included content?” Pre-register scoring and sample size. Main metric: correctly answered question fraction, plus each-class confusion matrix and time-to-correct-answer. A valid answer for an unsigned upstream capture may be **unknown**. Do not fabricate user-study outcomes.

**H3, scientifically justified withholding:** Blind tests include equal-Mw methods, differing magnitude types, missing depth, null errors and a one-snapshot record. Count unsupported numerical claims per task and time-to-source. Check program assertions and external human reviewer judgments separately.

**H4, offline reproducibility:** On a second machine, first install required packages, pin signer key by independently communicated fingerprint, then disable networking. Verify a source package and recompute hashes and scientific values; alter one file byte and confirm failure. Record Windows build, Python/dependency versions and actual network-disconnection evidence. Only then call the offline workflow independently validated.

**H5, actual USGS revision frequency:** Choose a pre-declared cohort of event IDs and acquisition schedule; preserve each HTTP response and headers, local/UTC capture time, `updated`, stable event ID, source contributor and byte hash. Deduplicate identical captures; explicitly log failures and study withdrawals. Compare *observed* changes per event, not just the current source record. If all captures match, the correct number of observed revisions is **zero**.

## 7. Competing solutions and strategic scope

### Prior-art reality check (what is genuinely distinct?)

| Existing approach | Already does this well | RIVRAQ's tested or proposed distinction | Honest caveat |
| --- | --- | --- | --- |
| [USGS ComCat event/products](https://earthquake.usgs.gov/data/catalog/products.php) | Authoritative event record and per-product updates, with source contributors | Single locally preserved response, two-source-clock passport, conditional measured-field diff, offline portable copy | We cannot claim better completeness or more authoritative history than USGS. |
| [Sigstore](https://docs.sigstore.dev/about/overview/) | Standardized verifiable digital signatures, identity and supply-chain attestations | Scientific interpretation is recomputed from original bytes; provenance questions are explicit in UI | Our **self-issued local key has weaker identity guarantees**, not stronger crypto. |
| [W3C PROV-O](https://www.w3.org/TR/prov-o/) | Standard model for origin, agents and activities | Concrete science-specific client and user experience | Current manifest is bespoke, not PROV-O interoperable. |
| Signed JSON/ZIP backup | Offline retention and integrity | Missingness-aware scientific comparisons and fail-closed numerical claims | Need a controlled user study to show this matters in practice. |

### Possible scientific contribution: typed *claim admissibility*, not a trust score

Define a claim \(c\), captured evidence \(D\) and a set of domain prerequisites \(G_c\). The proposed rule is a **logical conjunction**, never a disguised 0–100 trust score:

\[
\mathrm{Admissible}(c\mid D)=\bigwedge_{g\in G_c}g(D).
\]

For *an approximate energy-ratio estimate*, the required gates are two captured snapshots of the same event, two finite magnitudes, identical magnitude types, and a supported moment-magnitude method. For *statistical significance of relocation*, the gates would require calibrated publisher uncertainty semantics and covariance/independence treatment — these are **not satisfied** by our saved data. For *publisher-authenticated origin*, a source URL or RIVRAQ's own signing key cannot satisfy the required publisher signature/attestation gate. The prototype already applies relevant qualitative gates; a domain-typed machine-readable claim ledger with human test evidence is an **unimplemented research extension** and a stronger candidate for genuinely publishable novelty than conventional “signed ZIP” functionality.

**Version note:** this paragraph originally described the v0.1 research proposal. The basic machine-readable four-family gate ledger is **now implemented in v0.2** (see §11.4), signed and recomputed by the verifier. A standardized interoperable ontology, source covariance model and blinded human test remain unimplemented.

The research question becomes measurable: **Does explicitly tracking unavailable prerequisites reduce unsupported scientific claims in a blinded evaluation against generic JSON readers and signature viewers?** That comparative study has not occurred yet.

| Direction | Opportunity | Why deferred / selected |
| --- | --- | --- |
| AI earthquake predictor / risk alert | Dramatic pitch | Scientifically and ethically inappropriate without specialized validation; emergency domain. |
| Decorative waveform or pseudo-terrain | Eye-catching | Misleading if not tied to actual instrument traces or DEM; forbidden. |
| Generic AI assistant | Broad audience | Hallucination and paid tokens obscure the evidence-integrity problem; no competition AI obligation. |
| Pure blockchain/signature clone | Strong primitives | Ignores meaning/uncertainty; well-established prior art. |
| **RIVRAQ source-aware scientific evidence continuity** | Verifiable, explainable, deployable and measurable | **Selected.** Compelling negative results (“unknown”) are a feature, not a flaw. |

## 8. GenHacks validation and honest demo plan

Based on provided competition page: **Impact, Technical Execution, Creativity and Presentation each weigh 25%**. The **Open** track permits an evidence workbench without AI, Kiro, LLM credits or mandatory proprietary APIs. **Re-check eligibility, Egyptian residence exceptions, school/student status, submission cutoffs and written rules** before official submission; this file alone is not an eligibility ruling.

**Impact:** explain the exact cost of citing mutable records, name concrete users, show one real recorded event with missing uncertainty fields and no invented history. **Technical execution:** authentic-source request, exact byte preservation, source-pinned comparison, signing, offline tamper verification, negative tests, and a real running app. **Creativity:** accessible end-to-end trust boundary with scientific withholding. **Presentation:** beautiful but honest; raw bytes and uncertainty visible. No unearned “first in the world” claim.

**Proposed ≤3-minute demo:** 0:00–0:25 problem; 0:25–0:55 **saved REAL USGS** single view and unknown uncertainty; 0:55–1:20 clearly **SYNTHETIC** two-version numerical walkthrough; 1:20–1:55 export source capsule; 1:55–2:20 offline verify success then tamper and failure; 2:20–2:40 distinguish signer-local trust versus USGS origin; 2:40–3:00 measured test results, future source audit and key value proposition. Keep synthetic label visible whenever on-screen. Judges should get public source, repo, ≤3-minute public demo and one-click instructions.

## 9. Acceptance checklist and next scientifically ambitious upgrades

- [x] New standalone RIVRAQ project, zero dependency on previous ideas/projects.
- [x] Archived authentic USGS-source event bytes with exact known hash and real source URL.
- [x] Deterministic synthetic two-version exercise separately labelled.
- [x] Explicit source/method/units/missingness contract and guarded mathematics.
- [x] Locally signed Ed25519 ZIP with original raw source bytes + recomputed comparison.
- [x] Standalone verifier with optional separately trusted key and negative tamper tests.
- [x] Interactive local UI, official live fetch, manual import, curated source, export and verification.
- [x] Windows one-click Python bootstrap, dynamically reserved loopback-only free port.
- [ ] Observe at least two genuine distinct responses of the same USGS event with logged provenance.
- [ ] Cohort data-quality analysis: missingness, duplicate IDs, update rate by type/time, failure rates, coverage.
- [ ] GeographicLib WGS84 comparison, spherical distance error distribution and edge cases.
- [ ] Source-based and correlated magnitude errors + pre-registered validation before any uncertainty interval.
- [ ] RFC8785-compliant v2 cross-language manifest, independent verifier and key lifecycle.
- [ ] Trusted timestamp/external attestation, source contributor lineage and product-version joins.
- [ ] Public accessibility, mobile/Windows visual QA, real human usability study and repository.
- [ ] Real ≤3-minute demo recording and official eligibility/rule check, Devpost submission.

## 10. Structure and reproducibility

- `science.py`: source JSON/event parser, strict units, domain bounds, conditional equation and warnings.
- `capsule.py`: raw ZIP protocol, Ed25519 signer/key storage, offline-verifiable manifest and consistency checks.
- `verify_offline.py`: standalone CLI verifier; verify without network **after** Python dependencies installed.
- `app.py`: loopback-only evidence service; official USGS source request, curated and synthetic routes, import, capsule export and verification.
- `static/`: v0.1 included an illustrative coordinate **schematic**; **v0.2 replaces it** with sourced Natural Earth geography (not terrain or recorded waveform), while retaining the old assets in the worktree for historical comparison.
- `data/`: exact saved USGS bytes + hashes/source log; `tests/`: bounded repeatable mathematical, API and cryptographic checks.
- `data_quality.py`: reproducible **descriptive** 86-record feed audit; no source-population or statistical extrapolation.
- `launcher.py`, `START_RIVRAQ.bat`: bind OS-selected ephemeral TCP port, keep same socket reserved, launch UI automatically once HTTP health responds.

**Permanent rule:** no dramatic number, uncertainty bound, source-origin badge, trust verdict, 3D scientific graphic or prize-winning novelty statement may exceed what the included primary evidence and tests directly establish.

### 29 November 2026 execution log (measured, not speculative)

1. Downloaded exact USGS one-event GeoJSON and 4.5+ rolling-week feed, preserving raw bytes; source URLs, write-clock provenance and cryptographic hashes recorded in `data/README.md`.
2. Reproduced feed grain and data-quality findings from raw bytes with `data_quality.py` and tests; **86** unique event IDs, `horizontalError` missing **86/86**, `depthError` missing **86/86**, documented method composition.
3. Implemented source parser, scientific comparison and negative withholding gates, package signing/verification and independently usable command-line verifier.
4. Implemented five local user journeys: synthetic two-view illustration, saved authentic-source one-view, live official API fetch, user-provided GeoJSON import, signed-capsule verification; real-feed data-quality pane supplements them.
5. Python unit/API/security/launcher/data-quality test run: **53 tests PASS**. JavaScript `node --check` **PASS**.
6. Started a real Uvicorn server with an OS-selected localhost port from the launcher and successfully accessed HTTP health, `/api/demo`, `/api/official-curated`, `/api/research/quality`, `/api/capsule/curated` and verified its exported ZIP through HTTP: **PASS**.
7. Tried a graphical browser screenshot using the provided Chromium wrapper; its browser executable `/usr/lib/chromium/chromium` was missing. **Visual QA on Windows/browser is NOT PASSED and remains open.** The server smoke test passed independently of browser availability.

All v0.1 claims are limited to these observations. There is no external user study, no observed historical source revision in the real sample, no universal security proof and no real Windows double-click test yet.

---

## 11. Design-science iteration v0.2 — real geography, clarity, formal claim gates (HISTORICAL)

**Prompt for this revision:** the previous screenshot showed an ungrounded decorative map, too much technical text above the user task, undersized controls and no spatial hierarchy. That is a substantive usability problem, not just a style preference: trust distinctions lose their value when users cannot find them.

### 11.1 Why this project, precisely for GenHacks?

The current rules allocate **25% each** to Impact, Technical, Creativity and Presentation. The **Open** track accepts useful software without mandatory AI, cloud costs or Kiro. Unlike a generic AI chatbot or earthquake simulator, a source-aware research artifact allows an independently checkable live demo within three minutes. Its defensible premise is **reducing unsupported scientific conclusions while preserving observable original records**. See sections 1, 2, 6–9 for scope, competition and evaluation. The project's **novelty and superiority are research hypotheses**, not proven win claims.

### 11.2 The real cartographic source (added, not fabricated)

We downloaded the original **Natural Earth 1:50m Land** public-domain vector dataset from the primary host:

- Original URL: `https://naturalearth.s3.amazonaws.com/50m_physical/ne_50m_land.zip`
- Raw source ZIP SHA-256: `0b8e670cf80dce9cbebe2a193bc44ba5602758c22e1fa603980553646d7ff162`.
- Original archive includes shapefile + projection + source README. Preserved under `data/ne_50m_land_source.zip`.
- Source license: https://www.naturalearthdata.com/about/terms-of-use/ (**public domain**).
- Converted with GDAL `ogr2ogr` to a real GeoJSON layer (`static/data/land.geojson`), 1,420 source features. Derived GeoJSON SHA-256: `98853fdd73be9ac1ca202c28873dfdf09a712250d2117f3214d17949ae161850`.
- Exact provenance and reproduction command: `static/data/SOURCE.md`. Source and derivative hashes pinned by independent unit tests.

The 1:50m layer is generalized geography. **Its polygons are not synthetic**, but it is *not* high-resolution coastline, satellite imagery, topography, seismic waveforms or ShakeMap shaking prediction. Small islands/structures can be missing. RIVRAQ does not imply that zooming creates detail not present in source. Its only event point is from archived/live source coordinates, and the fictional demo marker is explicitly labelled **fictional**. No basemap is generated from a made-up curve.

**Local view projection (browser display only):** with map center (\(\phi_0,\lambda_0\)) and visual scale \(k\) px per angular degree, the simple local equirectangular view computes

\[
x=x_0+k\cos\phi_0\cdot\mathrm{wrap}_{[-180,180]}(\lambda-\lambda_0),\qquad
y=y_0-k(\phi-\phi_0).
\]

Drag and zoom change the view center/scale; they do not alter the USGS source coordinate. This projection is **for visualization, not metric calculation**; scientific displacement remains calculated separately using spherical haversine, and an ellipsoidal GeographicLib upgrade remains open. Antimeridian path discontinuities are split to avoid spurious long cross-world lines. Coastal source resolution, source nullness and absence of location confidence intervals remain explicit.

### 11.3 User experience design as falsifiable hypothesis

| Old interface defect | v0.2 change | Measurement we still need |
| --- | --- | --- |
| Synthetic sample loaded first, despite being fictional | The **real saved USGS record loads by default**; synthetic is explicit second mode | False-assumption rate: did observers incorrectly believe the demo was actual USGS? |
| Fake-looking coordinate schematic | Real offline Natural Earth polygon context with source event marker and attribution | Correct identification of the region, understanding of map resolution limitations. |
| Wall of technical metadata | Single event card: place, magnitude, depth, status, timestamps and one core action | Seconds to answer “what is this event?” and to export evidence. |
| Duplicate cards for one real snapshot | One obvious “No earlier version captured” state | Rate of inventing a nonexistent earlier magnitude. |
| Signature/source uncertainty buried in tiny footnotes | Separate concise integrity/signer/publisher questions | Three-question trust comprehension score. |
| Multiple panels full of science | Research assumptions, raw provenance, 86-event quality audit and claim gates inside optional disclosures | Task completion time and scanability for novice vs researcher. |

**Pilot evaluation protocol (not performed):** recruit a convenience sample to expose usability defects, then a balanced randomized study against a baseline JSON/ZIP workflow. Pre-register tasks and scoring *before* recruitment: (a) locate event magnitude/source timestamp, (b) decide whether a real historical change is observed, (c) identify which entity signed the capsule, (d) distinguish unavailable uncertainty. Record time, correctness, error type and network availability. Present counts and confidence intervals rather than claims of significance from small pilots. The current desktop review is internal UI QA, not an external usability study.

### 11.4 Formal, machine-readable scientific claim admissibility

RIVRAQ now returns `claim_admissibility` as deterministic, machine-readable gate decisions alongside raw fields and comparison. The capsule signs these gates and its offline verifier *recomputes* them from source bytes. For a claim \(c\) with prerequisite set \(G_c\):

\[
\mathrm{Admissible}(c\mid D)=\bigwedge_{g\in G_c}g(D).
\]

At present the four gate families are:

1. **Observed real source revision:** requires two source captures with the *same* event ID, recorded official API provenance from the same source URL, a changed tracked field, and strictly increasing publisher `updated` timestamp. A synthetic pair or a single real capture **does not qualify**.
2. **Approximate relative energy:** requires two captured values, non-null finite magnitude, identical recognized moment-magnitude method; even when true, it is limited to *estimates* and never to physical intensification.
3. **Significant relocation:** **always withheld** until a validated location-error and covariance model exists, even when two point coordinates differ. This is intentional scientific abstention.
4. **Cryptographically authenticated USGS-origin bytes:** **always withheld** in v0.2 absent a publisher signature/attestation; a valid RIVRAQ local package signature does not satisfy it.

The conjunction logic is deliberately not a probabilistic confidence score; the frontend shows compact **ALLOWED / WITHHELD** statuses with reasoning only when the user expands Research. More advanced magnitude covariance and geographic error treatment remain proposed work (section 4), not implemented results.

**Suggested primary future research hypothesis:** Compared with a generic data viewer and a generic signed archive, a typed machine-readable scientific claim gate with a human explanation reduces unsupported numerical claims. Establish this via pre-registered user testing; current code correctness is not proof of user benefit.

### 11.5 Reproducible measured state, including outstanding limitations

- **58 Python unit/API/cryptographic/data-quality/cartography tests PASS** after v0.2 changes, including original source and derived map hashes, 1,420 real geographic features and Ryukyu/Naha region coverage checks.
- `node --check rivraq/static/dashboard.js` **PASS**.
- Visually inspected the final running desktop interface in actual Chromium at **1363×1023**, including the real USGS map, fictional revision map and compare panels. Restarted the server and re-inspected the revised **WITHHELD** claim-gate display after the final frontend/backend integration changes. This is internal desktop QA, not user research.
- Live HTTP v0.2 smoke, genuine Windows double-click test, keyboard accessibility, 390px mobile browser and study are separate checks. The v0.1 technical HTTP smoke passed; v0.2 HTTP smoke must be repeated against the packaged version.
- The archived real USGS event is still **one real source view**, not a fabricated genuine revision.

**Source priority for the next substantive phase:** capture at least two genuine USGS revisions for one event with timestamps and product identity; implement a labeled ComCat product-version lineage graph; evaluate the claim-gate false-assertion rate with humans. This is more scientifically persuasive than adding additional decorative animations or unsupported machine learning.

### 11.6 Experimental measurement blueprint — pre-register before claiming a benefit

The primary hypothesis should have a *behavioral* end point, not merely unit-test coverage. For user (i) and task (j), let (U_{ij}=1) if an independent blinded assessor judges the submitted conclusion **unsupported by the available data** (e.g., claiming statistical significance from a coordinate difference with no uncertainty model), otherwise (U_{ij}=0). Define:

\[
\widehat p_{\mathrm{unsupported}} = \frac{\sum_{i,j} U_{ij}}{N_{\mathrm{answered}}}, \qquad
\widehat\Delta=\widehat p_{\mathrm{RIVRAQ}}-\widehat p_{\mathrm{baseline}}.
\]

The reduction hypothesis predicts \(\widehat\Delta<0\). Crucial guardrails: report **unanswered/abstained tasks as a separate rate**, task completion time, factual-answer correctness and false withholding; an app that withholds everything may have a zero unsupported-claim rate yet be useless. Report raw counts and 95% intervals using a preselected method suitable for the randomization unit; never treat many tasks from one user as independent people.

Use a randomized, counterbalanced design with equivalent real-source cases (single authentic snapshot, genuine changed revision **once acquired**, identical response recapture, missing magnitude methods, synthetic source clearly labelled) and a plain JSON + ZIP baseline. Blind the answer grader to condition; allow a practice task but never re-use its event in scored tasks. Choose sample size after pilot estimates of between-person variance and target effect, not after looking at the desired significance result. Register exclusions, failed runs, network state and timestamp beforehand.

For a genuine source-lineage extension, record each capture as an append-only node \(v_i=(\text{event ID},\text{source URL},\text{source updated},\text{captured at},\text{SHA256})\), and create a directed observed-change edge \(v_i\to v_j\) only when the stable ID and publisher source identity agree, captured bytes differ, and publisher `updated` increases. This is a **proposed extension**, not a currently implemented historical USGS revision graph. It avoids equating repeated network fetches with genuine publisher changes. Use the official ComCat product-version mechanism to validate contributor-level claims before upgrading beyond this conservative edge rule.

---

## 12. The Evidence Continuum iteration v0.3 — restrained futurism and source-intelligible microfeatures (HISTORICAL)

**Design hypothesis:** an evidence product should visually tell its own story: **geographic source → captured bytes → offline-verifiable capsule**, while never rendering a purely decorative scene as if it were scientific measurement. We implemented a real HTML/CSS/SVG hero, not the generated picture as a bitmap overlay; the hero's source coastline paths are cloned from the *same locally bundled Natural Earth vectors* as the interactive map, while luminous curves, rings and a stylized archive vessel are visibly design motifs. The design uses only native browser code, no WebGL, third-party UI library, server tile keys or animation subscriptions. The human test for cognitive load and accessibility is still open.

### 12.1 Authentic observation geometry, without an invented score

The 29 Nov 2026 saved `us6000ue97` detail response contains numeric observational fields which are more scientifically interesting than a generic "verified" badge:

| Exact field | Saved source value | Unit / interpretation | Why it is *not* a confidence interval |
| --- | ---: | --- | --- |
| `nst` | **52** | Count of seismic reporting stations used in the location calculation | Does not quantify magnitude or epicenter error by itself. |
| `gap` | **73** | Degrees; greatest azimuthal station-coverage gap | A geometry diagnostic, not a calibrated standard deviation. |
| `rms` | **0.85** | Seconds; RMS travel-time residual | A residual, not magnitude error or direct horizontal positional error. |
| `dmin` | **0.967** | Degrees; angular separation to nearest station | Not kilometers; do not apply the old `km` label used by different historical/ENS formats. |

The parser validates count/units/ranges, keeps missing values `null`, and exports the context inside the signed, independently recomputable capsule. The visible ribbon shows `nst`, `gap`, `rms` with explicit units; `dmin` stays available in structured API output. Source-dependent gaps are not filled by regional averages, and no aggregate score is computed.

**Primary definitions:** [USGS detailed GeoJSON schema](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson_detail.php); [USGS earthquake-processing LocationResult specification](https://github.com/usgs/earthquake-processing-formats/blob/master/format-docs/LocationResult.md); [USGS ComCat documentation / event terms](https://www.usgs.gov/programs/earthquake-hazards/anss-comprehensive-earthquake-catalog-comcat-documentation). LocationResult describes `MinimumDistance` in degrees and `RMS` in seconds. Never substitute these terms for calibrated source uncertainty fields.

### 12.2 Source provenance objects, not fake event revision history

Official [ComCat product semantics](https://earthquake.usgs.gov/data/comcat/products.php): a version key is source + product type + code + product update time. `preferredWeight` and update recency determine which of several same-type products is preferred, but **different products do not imply that prior event responses were captured**. RIVRAQ v0.3 extracts the bounded, well-formed list from archived source bytes:

- `origin` · source `us` · code `us6000ue97` · one listed product object.
- `phase-data` · source `us` · code `us6000ue97` · one listed product object.

Those are **two distinct product types, not two timestamped versions of one type or two historical whole-event views**. The existing real-capture revision gate therefore remains `WITHHELD`. The optional accordion shows each contributor, type, code and publisher product update time. It is a source *peek*, not exhaustive ComCat history. A safe fixed maximum of 48 records protects the local UI from unbounded source products; some larger source objects may be omitted. The system does not rank authoritativeness using `preferredWeight` or other implicit heuristics.

### 12.3 One-click capture reference / reproducible science communication

The clipboard button generates a plain-text capture reference containing source URL, event identifier, publisher `updated` clock, **untrusted local** acquisition clock, provenance label, exact original-byte SHA-256 and count of actually captured event views. It explicitly states whether a genuine observed revision meets the gate and that the digest is not publisher attestation.

The reference is **not an academic DOI, certified chain of custody, immutable externally witnessed timestamp, or an original publisher signature**. Its practical value is reproducible identification and fast fact-checking; peer evaluation should measure whether users copy more complete provenance and make fewer false source-authenticity statements compared with copying a bare URL alone.

### 12.4 Next candidates, ranked by research value rather than visual flash

1. **Measured real update capture and method transition marker.** Preserve two distinct official responses to the same event; annotate a change from e.g. `mb` to `mww` as an estimator-method transition, not physical change. Needs a documented acquisition schedule, source provenance and negative cases. High value, not yet implemented as a persisted longitudinal archive.
2. **Explicit source-product history per contributing agency.** Join actual product keys/versions from authoritative ComCat detail and present a timeline with source IDs and preferred-product changes. Do not infer versions from `products` arrays of mixed types alone.
3. **Uncertainty-aware relocation gate.** Remain `WITHHELD` until publisher error field semantics, error covariance and a validated WGS84/geodesic model are identified and evaluated. A 0.5-km distance between estimates is **not** proof of a significant shift.
4. **Human falsification study.** Pre-register unsupported-claim rate, false-withholding, successful citation provenance, task completion and accuracy for a controlled trial against a basic JSON source viewer; do not assert success beforehand.

**Current implementation check:** the local scientific/UI/API/cryptography suite increased from 58 to **62 tests**, including pinned authentic observation units, source product identity, missing fields, invalid input guards and the existing signature/tamper verification tests. Actual visual browser QA covered the desktop hero, real cartography, accessible source picker and clipboard feedback. A genuine Windows launcher run, 390-px mobile QA and an external participant study are not yet demonstrated.

---

## 13. Evidence Atlas v0.4 — persistent source science + editorial geographic clarity (HISTORICAL)

**Authorized implementation:** 29 November 2026. User requested all previously agreed geographic/scientific/UX additions and clearer viewer stages. Reproducible implementation, limitations and future studies are recorded in [VALIDATION_PROTOCOL_V0.4.md](VALIDATION_PROTOCOL_V0.4.md). This section supersedes v0.3's UI-runtime status, not its historical source observations.

**Measured implementation changes:** SQLite-backed content-addressed local acquisitions with raw bytes, source URL, capture UTC, original SHA-256 and available HTTP metadata. Source records group strictly by (event ID, acquisition provenance, source URL). The live-event library lists persisted captures after in-memory history is discarded. User imports and official fetches do not accidentally enter the same revision chain. Observed unique versions remain at most eight in each displayed report; earlier captures remain in the local database.

**Cartography:** a MapLibre GL renderer attempts OpenFreeMap's OSM-derived Fiord/Liberty styles for names and actual zoom-dependent vector detail; a separately requested hillshade derives 2D terrain shading from Mapterhorn DEM tiles. These features require internet and external tile/CDN services. Source-view coordinates are sent as geographic tile requests; raw USGS source bytes remain local. If remote mapping fails, the bundled genuine Natural Earth 1:50m outline remains visible. Since *high-detail* offline Protomaps region tiles/glyphs/sprites have not been downloaded and packaged, that release gate remains open. No fabricated map features, shaking polygons or uncertainty ellipses were added.

**Scientific math:** `geographic_distance` uses GeographicLib's WGS84 inverse geodesic when installed (the pinned startup includes this), otherwise returns the explicitly labelled spherical fallback; both results are geometric only. There is still no calibrated covariance model; `statistically_significant_relocation` stays false. Comparisons carry their distance method in their signed report.

**Human interface:** Capture → Understand → Verify, clear actual-loaded-source banner, hidden stale event content while a live/import operation awaits, observed capture timeline, concise “what can be claimed” card, layered map chooser and user-discoverable citation/receipt actions. Source-to-claim W3C PROV-O JSON-LD export is intentionally unsigned and has no asserted upstream USGS publisher signature.

**Testing scope:** updated source/API/science suite with persistence/deduplication, mocked ordered revisions, source separation, imported capsule, JSON-LD receipt and method labels. A mocked `urlopen` response tests logic but is NOT a genuine new USGS revision. Do not conflate it with real-world data acquisition.

**Unfinished:** live atlas visual validation with internet on actual Windows Chrome, high-detail offline PMTiles, independent user comprehension study, real longitudinal revision capture, representative event cohort, short competition video, and final submission/rule checks. The environment's local headless Chromium could not start because its binary package was missing; a separate cloud browser could not connect to this executor's loopback port. Consequently v0.4 has code/tests/HTTP validation but no claimed v0.4 visual browser screenshot proof.

---

## 14. RIVRAQ v0.5 — a functioning library path, two OSM providers, and a falsifiable observational data laboratory (HISTORICAL)

**Date:** 29 November 2026. The user reported v0.4 still displayed the old generalized map even on a working internet connection and asked for significantly improved map detail, source-based insights and tasteful motion. The root error is now explicitly documented, with the fixed implementation and QA matrix in [VALIDATION_PROTOCOL_V0.5.md](VALIDATION_PROTOCOL_V0.5.md).

**Crucial regression correction:** MapLibre GL JS v6.20.0 no longer ships the old UMD `.js` artifact referenced by v0.4. The real v6 distribution is `.mjs`. Also, a map created inside an element hidden with `display:none` has zero layout size. Therefore **the previous code path itself could prevent the detailed atlas loading independently of internet access**. v0.5 pins the MapLibre v5.21.1 UMD bundle and license locally inside the ZIP, and renders the map into a non-hidden, full-sized background layer; it only becomes visible after a successful load. OpenFreeMap OSM styles and the independent VersaTiles OSM style remain online dependencies; the app attempts an alternate provider before showing truthful offline coastlines.

**Empirical sample:** the retained original M4.5+ USGS weekly GeoJSON response has 86 unique event IDs. The source-parsing code now computes the magnitude-bin histogram **48, 30, 5, 1, 2** for bins `[4.5,5.0),[5.0,5.5),[5.5,6.0),[6.0,6.5),[6.5,∞)`. It also computes numeric geometry depth categories **60 shallow under 70 km, 20 intermediate 70–300 km, 6 deep ≥300 km**, and reproduces exact magnitude-method and missingness denominators; no chart bar is a hardcoded decorative proportion. The USGS report [Determining the Depth of an Earthquake](https://www.usgs.gov/programs/earthquake-hazards/determining-depth-earthquake) establishes those depth categories. This is a descriptive audit of a single selected captured week; there is no predictive Gutenberg–Richter fit or spurious global completeness assertion.

**Microfeature decisions:** a source-clock elapsed duration appears in the event card with the explicit warning that it is not initial-publication delay or proof of revisions; map popup surfaces genuine coordinates and depth while warning a point is no hazard footprint; real source-derived chart bars make method discrepancies and missingness discoverable; the map status and retry identify external dependency failures. All of this directly serves comprehension and inspection. The animated orbit, progress reveal, bar entrance and glowing pin are **decorative** with motion-reduction support. Each stage is kept visually distinct without inventing confidence scores.

**Scientific contribution still to validate:** propose a pre-registered user comprehension study that counts unsupported inferences about source revisions, location uncertainty, event footprint and signer provenance. A research question is not a proven improvement. Retaining two distinct genuine USGS versions for a longitudinal sample remains a priority and has not been substituted with synthetic examples. Likewise, the locally integrated map has not yet been visually confirmed on an actual networked Windows browser; its production provider success must be checked with the new on-screen diagnostic rather than assumed.

---

## 15. RIVRAQ v0.6 — operational-source explorer, cartographic resilience and evidence semantics (HISTORICAL)

**Implemented:** 29 November 2026. Full protocol, primary benchmark URLs, exact new tests, contrast calculations, risk disclosures and next-study design: [VALIDATION_PROTOCOL_V0.6.md](VALIDATION_PROTOCOL_V0.6.md).

### 15.1 Information architecture and the necessary competitive distinction

The live USGS earthquake map was directly inspected: it presents a filterable event list linked to a map and offers a standard map fallback when graphics acceleration is blocked. Published Copernicus Browser material emphasizes discovering sources and comparing layers/times. RIVRAQ learns from these interaction principles **without copying their domain or claiming feature parity**: RIVRAQ is fundamentally an *evidence continuity and scientific abstention* product, not an event tracker or geospatial image-comparison system.

The archive explorer reads the **already saved and SHA-256-identifiable 86-record USGS summary**, provides source-scoped magnitude, method, depth and text filters, and allows one-way preview of a record's reported point. A preview pin is brass and visually separate from the primary actual evidence event; a separate explicit action prepares, but does not trigger, a fresh detailed capture. No row contains or implies historical revisions or a geometrical confidence circle. The explorer's latency is low because records load only when its collapsed panel opens and are paginated 16 at a time. This is an interface-scope decision, not a measured user retention benefit.

### 15.2 Mapping state transitions and OSM licensing

The map now offers 3 materially distinct data paths: (a) **GPU vector** OpenFreeMap/VersaTiles; (b) **no-GPU raster** Leaflet 1.9.4 with online `tile.openstreetmap.org` viewport tiles, automatically invoked for missing WebGL or both vector-provider timeouts; and (c) **true locally available generalized coastlines** from Natural Earth 1:50m. Source point coordinates are consistent across modes. The local ZIP bundles MapLibre and Leaflet; detailed map data itself still needs live connectivity. OSM Foundation's [tile usage policy](https://operations.osmfoundation.org/policies/tiles/) requires human-view viewport usage, visible attribution, identifiable browser referer, normal HTTP cache behavior and no bulk downloads. Tile service has no guaranteed uptime; high-traffic public deployment would need a suitably contracted or independently served provider.

The map is intentionally **not** a hazard, shaking, damage, or depth contour map. A relocated epicenter point without calibrated uncertainty is a geometric difference only. Switching map providers never changes or certifies the source evidence. The special gold archive marker flags a *source-summary preview*, not a revised historical measurement.

### 15.3 Empirical source controls and testable scientific assumptions

The authoritative `raw_sha256` of the retained original feed is returned by both `/api/research/catalog` and `/api/research/quality`; event IDs and time values come only from saved source bytes. Exactly **86** features in that local capture have valid geolocations and distinct source links. All **86 feed summaries** lack specified horizontal/depth error fields; this does not generalize to detailed products or global populations. `WITHHELD` claim gates and explicit `null` stay central.

Original scientific studies including Hofman, Goldstein & Hullman, *CHI 2020* ([original publication](https://www.microsoft.com/en-us/research/publication/how-visualizing-inferential-uncertainty-can-mislead-readers-about-treatment-effects-in-scientific-results/)) and a 2023 study of **expert** inferential-vs-outcome uncertainty judgments ([open publication](https://pmc.ncbi.nlm.nih.gov/articles/PMC10438372/)) demonstrate that uncertainty display design can alter effect-size interpretation. Our inference is narrower: withholding **unsupplied** statistical uncertainty is better-grounded than fabricating a circle or confidence interval. Whether this helps RIVRAQ users must be tested in a preregistered provenance comprehension experiment. No new physical earthquake equation or empirically validated breakthrough has been claimed.

### 15.4 User-directed visual system with verified token contrast

The new art direction is **Obsidian/Midnight Iris/Pearl/Brass**. Functional differentiation: Iris signals action, Sage verified local integrity, Brass sample-preview/caveat, Pearl original-source explanations. Evidence truth is expressed **by words and provenance**, never color alone. The exact sRGB/WCAG luminance audit calculates 9 token-pair ratios between **5.35:1 and 15.13:1** against the stated 4.5:1 text or 3:1 focus minimum; control-specific/whole-page accessibility has not been certified. Relevant standard: [WCAG 2.2](https://www.w3.org/TR/WCAG22/).

**Verified implementation:** 80 Python tests; source explorer and no-WebGL-to-raster DOM transition interaction tests with isolated jsdom; nine contrast token gates. Direct visual QA of the current version on the user's Windows Chrome/Edge and internet-connected tile provider is still open. The architecture retains a one-click reservable-port launcher, offline verification and local source integrity independent of mapping services.

---

## 16. RIVRAQ v0.7 — explicit measured-vs-metadata semantics, integrity challenge and responsive acceptance (HISTORICAL)

**Implemented:** 29 November 2026. The prior v0.6 content remains part of the audit history; the current release checklist, corrected map timeouts, input bounds, genuine test results, responsive-matrix and unresolved gates are documented in [VALIDATION_PROTOCOL_V0.7.md](VALIDATION_PROTOCOL_V0.7.md).

**New reproducible scientific distinction:** a record can have a changed publisher update clock or review status with exactly zero changed measured values. Define the tracked scientific-field set as magnitude, estimator type, latitude, longitude and depth. Count distinct fields from the actual serialized first/last source comparison; display **metadata-only** when only clock/review differs. Do not present that update as earthquake movement, magnitude change, statistically significant relocation or a source-authenticated timestamp. The capsule-v1 gate `real_source_revision_observed` is retained to avoid silently invalidating signed ZIPs, with exact-meaning clarification in the interface; protocol-v2 terminology migration remains future work.

**Concrete empirical cryptography experiment:** a new one-click verification challenge creates a fully **fictional** signed capsule, verifies baseline success, modifies only an included raw GeoJSON member without updating its signed manifest, and demonstrates that verification rejects the altered bytes. A valid signature does not prove upstream USGS authenticity or ground truth. Malformed ZIP member read exceptions are typed controlled rejection; API/frontend/CLI compressed-package size limits align at 10 MB (with smaller per-member limits). Added regression tests protect both.

**Viewport and cartography:** readably larger typography, mobile section navigation, tablet single-column map+event composition, touch-size map actions, no stretched empty event-card warning and map style/raster completion timeouts. The user-provided earlier screenshots reveal text-density and unused-card-area concerns; no on-device v0.7 rendering is falsely asserted. Source map remains either externally hosted OSM/terrain tiles or locally generalized Natural Earth geometry, never fabricated roads/relief/hazard imagery.

**Acceptance:** 86 Python tests, three JavaScript DOM checks, 9 color-pair audits and a real HTTP smoke (including genuine synthetic capsule tamper rejection) passed. A headless Playwright/Chromium viewport helper at 320/390/768/1024/1440/1920 is now part of the testing materials, but **the binary Chromium installation in this container is incomplete**; therefore physical/device and automated pixel-level screenshots remain open for user-run Windows/phone QA. No longitudinal genuine source update, independent human study or Devpost submission has been completed.

---

## 17. RIVRAQ v0.8 — Scientific Core v2, independent fingerprints, source methods and a 3D evidence world (HISTORICAL)

**Implementation date:** 29 November 2026. Exact mathematical and falsification contract, field-name provenance, release gates and visual intent: [VALIDATION_PROTOCOL_V0.8.md](VALIDATION_PROTOCOL_V0.8.md). v0.7 remains preserved as a prior release's audit history, not the current science contract.

**The new research distinction:** raw-byte change is not the same as a declared parsed semantic change; neither automatically proves a change in the main scientific estimate. RIVRAQ now computes three independent hashes per captured view: (1) exact original-byte SHA-256, (2) SHA-256 of normalized, declared parsed fields spanning estimate/method/uncertainty/source/observations/metadata, (3) SHA-256 of estimate plus method only. No fingerprint by itself authenticates a publisher or ensures complete upstream scientific meaning. Canonicalization is limited and documented, not a claim of standards-compliant JCS.

**Every transition matters:** distinguish endpoint comparison `first → last` from **all adjacent captured transitions**. The A–B–A case preserves intermediate changes in `adjacent_transitions`; an official-revision gate asks whether *any qualified adjacent pair* has same official-API source identity plus increased publisher `updated` time. A further gate asks whether a qualifying pair actually changed magnitude, estimator method or coordinate/depth estimates. Thus a metadata-only official record update is not an earthquake-estimate revision, and a returning endpoint cannot silently erase intermediate source modifications. This is a qualification based on captured record fields, not independent verification of the publisher's server clock.

**Source scientific fields:** the v2 code reads official event properties `magError`, `magNst`, `locationSource`, `magSource`, `net`, along with prior `horizontalError`, `depthError`, `nst`, `gap`, `dmin`, `rms`. Those units and null semantics derive from [USGS event terms](https://earthquake.usgs.gov/data/comcat/data-eventterms.php) and the [USGS CSV field guide](https://earthquake.usgs.gov/earthquakes/feed/v1.0/csv.php). No station count is reinterpreted as a probability or accuracy grade. Per-event missing covariance and correlated uncertainty continue to withhold relocation significance; model switching continues to withhold potentially misleading magnitude-energy comparisons.

**Signature compatibility decision:** new signed `rivraq-evidence-capsule-v1` ZIP manifests carry a recomputed and verified `scientific_core_v2` addendum. Existing signed v1 manifests *without* the field remain valid; verification reports whether the v2 extension was actually checked. The older v1 comparison and gate fields are preserved so previously valid packages do not break. The separate JSON-LD provenance receipt is still unsigned and does not claim publisher attestation.

**User experience and 3D science communication:** a native WebGL mesh creates a real 3D globe, texturing coastlines from the bundled public-domain Natural Earth 1:50m polygon dataset. An event's reported coordinates determine the hero point. Perspective Earth, orbit geometry, evidence-vault card and night/orchid/sage gradients tell the *source → evidence → proof* story, but the 3D globe is **not the detailed map, a physically accurate geoid, an uncertainty model, a terrain elevation visualization or a hazard map**. Existing MapLibre/Leaflet remains the place for street names, detailed geographic inspection and actual user navigation. The site uses collapsed source-method and fingerprint disclosures, graceful no-WebGL SVG fallback, reduced-motion respect and responsive rules without asserting a full device compatibility certification.

**Scientific falsification program:** pre-register six negative and positive cases: bytes-only formatting; metadata-only publisher update; estimator-method switch; numerical estimate change with compatible methods; missing uncertainty; and qualified A–B–A revision reversion. Compare independent users' unsupported-claim error rates against a baseline raw JSON/USGS viewer, with completion time, source attribution and revision-recall secondary measures. A UI design theory is not peer-reviewed or empirically validated success.

**Acceptance details:** The new Python tests explicitly cover independent raw/semantic fingerprints, source uncertainty validation, A–B–A capture retention and local capsule extension compatibility. New mock-WebGL DOM tests cover globe initialization, source event marker, land geometry and an unsupported-GPU fallback. The contrast audit adds five static v0.8 tokens beyond v0.7's nine. Loopback smoke confirms runtime assets, current `/health`, source report, signed extension and integrity challenge. Native Chromium visual checks and genuine longitudinal official-source revisions remain open, to be stated transparently in handoff.

---

## 18. RIVRAQ v0.9 — actual ComCat product-version source corpus (HISTORICAL)

**Implementation date:** 29 November 2026. Complete measured example, original API URL, source hashes, counts, identity equations, UX choices, test gates and unresolved work: [VALIDATION_PROTOCOL_V0.9.md](VALIDATION_PROTOCOL_V0.9.md). This **supersedes the old v0.8 limitation that all genuine earlier revisions are unobserved**, but ONLY for the **actual ComCat product-level version objects**; RIVRAQ still has no independently retained complete previous whole-event GeoJSON view in these packaged three examples. The main full-event comparison remains scientifically gated and unchanged.

**Empirical corpus:** Three actual downloaded responses, exact SHA-256-locked bodies totalling 580,000 bytes (`us6000ue3p`, `us6000ucvm`, `us6000ud6h`), present **15** distinct source/type/code chains with more than one version and **38** previous included product versions. In the primary `us6000ue3p` / `us` / `origin` chain, later source product fields report identical magnitude 6.7 (`mww`) but coordinates `53.7187, 158.0792` → `53.7048, 157.9928`, depth `188.422` → `191`, evaluation status `preliminary` → `confirmed`. These are exact preserved **reported field values**, not an inferred physical earthquake movement or a significance claim. Product-specific `updateTime` differs from RIVRAQ acquisition time. Some other products change without tracked scalar fields changing; externally linked contents were not fetched. Both effects are represented plainly.

**Validation equation:** group versions by identical `(source, product_type, code)`, deduplicate identical `(source,product_type,code,updateTime)`, then sort ascending. The sum of `max(versions−1,0)` is the observed earlier-product count; compare a declared subset of scalar `properties` only between adjacent versions. No previous **whole-event** record, missing confidence bounds, complete historical upstream archive, or USGS digital signature is synthesized. Test-only same-source/different-type and duplicate rows must not inflate version counts. Exact bundled body hashes, offline raw download, SQLite persistence and live failure no-fallback all have automated tests.

**Product usability:** A separate Product history step shows three archived cases, intentional live fetch, readable version count and selected source-property differences, exact raw hash, original USGS URL, downloadable bytes and persistent caveats. Selection does not mutate Explore's event. New warm-lavender/aqua/brass atmospheric scheme, comfortable spacing, accessible buttons and separate 900/660/380 px layouts aim for a high-quality but sober scientific workbench. There are **21 audited opaque token contrast pairs**, not a blanket accessibility certificate. The prior native Chromium installation remains incomplete and in-browser real-device screenshots and user study remain unverified; no author claims observed delight or world-first novelty without external evaluation.

---

## 19. RIVRAQ v0.10 — machine-checkable claims and signed Evidence Passport (HISTORICAL)

**Implementation date:** 29 November 2026. Full source-to-verdict algorithm, testable conditions, raw JSON pointer contract, ZIP file and signature byte specification, offline verification, UX and open release gates: [VALIDATION_PROTOCOL_V0.10.md](VALIDATION_PROTOCOL_V0.10.md).

**Scientific contribution under test:** RIVRAQ now turns a selected **actual ComCat product version** into eight reproducible claim records. Each record states the evidence scope, checks, local SHA-256 and source object JSON pointer, explicit missing prerequisites and verdict (`SUPPORTED`, `NOT_OBSERVED`, `INSUFFICIENT_EVIDENCE`, `NOT_APPLICABLE`, `WITHHELD`). Recomputing the raw source is mandatory; no probabilistic score is invented. **USGS ShakeMap scalar differences must not be mistaken for revised origin values.** Genuine previous product versions, missing old event snapshots, statistical relocation significance, linked file contents and upstream signatures remain distinct facts. A PROV-O-aligned JSON-LD activity/entity graph represents local derivation only.

**Portable verification advancement:** The new signed `rivraq-claim-evidence-passport-v1` ZIP contains the exact 2026-11-29 acquired ComCat body, deterministic claim passport JSON, digest-covered manifest, self-issued Ed25519 signature and signer public key. The offline verifier rejects malformed members, invalid signatures, altered source bytes, altered passport bytes, and **semantic verdict changes that a local key holder re-signed** if they do not recompute from the retained source. This is consistency/integrity under a local key, not proof of original USGS source attestation. Old event-level evidence capsule protocol remains intact.

**Human-friendly evidence narrative:** An added section after product history reveals a compact three-step source→rule→verdict explainer, readable status summary, expandable prerequisite records, source JSON pointers and one-click JSON or ZIP export, followed by local ZIP re-verification. The background is layered night/orchid/teal ambient CSS with quiet orbit traces, not imagery meant to simulate geography or hazard. Increased typography and responsive 1000/660/370 px breakpoints target comprehension, with **31 contrast token tests**. On-device visual QA, expert comparison and pre-registered user testing are not yet complete; success is not asserted without empirical evidence.

---

## 20. RIVRAQ v0.11 — Human Experience (HISTORICAL)

**Implementation date:** 29 November 2026. See [VALIDATION_PROTOCOL_V0.11.md](VALIDATION_PROTOCOL_V0.11.md) for the explicit evidence-to-verdict copy contract, narrative artwork, bilingual RTL implementation, eight viewport × two language test matrix, token contrast results, observed QA, limitations and preregistered human-study proposal.

**The new visual layer is a real asset, not just a gradient:** `static/evidence_world.svg` contains an independently designed, entirely local source→evidence→verification composition. It is visible below the content across the viewport and again subtly inside the answer panel. It never supplies geography or creates a fictional hazard map. The only scientific map remains the genuine source-coordinate MapLibre/Leaflet/Natural Earth workflow with explicit online/offline limitations.

**User reading contract:** the first significant panel after the hero shows the selected source's actual event ID, count of captured whole-event views, the same source-scoped conditional claim summary as scientific `renderReport`, and an explicit missing-proof disclosure. A synthetic demo is unmistakably described as fictitious; no original scientific gates or values are changed to produce a simpler reading. The answer is linked directly to the geographic map, the scientific comparison and the separate genuine ComCat product-version archive.

**Language/bidi:** English/Arabic controls, persistent preference and document `ltr/rtl` switch cover the primary experience plus per-claim passport descriptions. Scientific coordinates, source IDs, JSON pointers and hashes keep left-to-right isolation. Some advanced research text and externally emitted diagnostics remain English; this is deliberately documented and not advertised as a 100% translation. A research-level Arabic term review is still warranted.

**Measured implementation checks:** 114 Python tests, six Node jsdom scripts including a new bilingual/RTL state-preservation test, the local HTTP smoke including static artwork delivery and actual signature re-verification, and **40 color-contrast token pairs** pass. A runnable Playwright matrix now targets 320/360/390/430/768/1024/1440/1920px × English/Arabic, but **could not execute** because the current runner has no working Chromium binary. Neither physical-device validation nor quantitative user-comprehension study has occurred. The design's reduction of misunderstanding is a falsifiable hypothesis, not an established result.

---

## 21. RIVRAQ v0.12 — Focused Pages and Source-Quality Science (CURRENT)

**Date:** 29 November 2026. Current exact protocol and release gates: [VALIDATION_PROTOCOL_V0.12.md](VALIDATION_PROTOCOL_V0.12.md). Informed by user inspection of the v0.11 screenshot and the ergonomics problem of putting map, raw changes, actual ComCat product histories, machine-examined claims, aggregate catalog, verification and detailed research on one enormous scrolling page.

**Experience architecture:** eight individually refreshable routes (`/`, `/explore`, `/compare`, `/history`, `/passport`, `/lab`, `/verify`, `/research`) served locally by FastAPI, swapped without a browser reload by a History API router. The original Lab and Evidence Passport DOM nodes are moved to independent page containers *without cloning*; filters, selected event/product, prior local requests, language choice and verification state remain live. `aria-current="page"`, desktop navigation rail, horizontally scrollable mobile navigation, page title/context and real Back/Forward transitions have explicit DOM tests. The home page gains clear four-way next decisions instead of forcing technical depth on everyone. Arabic/English controls translate the current-page context and primary navigation. A real source-neutral `evidence_world.svg` is retained and given soft color/lighting layers, with motion disabled on reduced-motion devices. The detailed science map is unchanged in meaning or provenance.

**New descriptive data science:** all quality checks retain their own denominator and originate solely in the pinned archived weekly USGS summary, hash `b175d99a7d540223423fe4cdf7cfad0550a4cb4b0717cea1ebff3957a00da30b`. Exactly 86/86 rows have unique IDs; 86/86 have valid finite Point coordinates, 86/86 include noninverted reported event/update time pairs, 0/86 have supplied `horizontalError` or `depthError` summary values. The new quality panel never combines them into an ad-hoc credibility score. Invalid coordinates, time inversions and duplicates are tested adversarially. Event-level detailed ComCat records may contain other uncertainty fields; nothing is extrapolated to the larger population.

**Scientific geometry limited to actual origin products:** only for two adjacent versions within one *identical* `(source, product type, code)` chain, both containing valid reported coordinates and type `origin`, calculate the WGS84 Karney inverse geodesic if GeographicLib is present, otherwise a labelled spherical Haversine fallback (mean Earth radius 6371.0088 km). For the archived `us6000ue3p` / `us` / `origin` pair, source reported locations `(53.7187,158.0792)` and `(53.7048,157.9928)` are ~5.89 km apart by the fallback. No covariance is supplied or estimated; this is **separation of source-reported point estimates**, not physical event motion, significance, uncertainty, hazard extent, or newly demonstrated seismological physics. Nonorigin or malformed coordinate products return `null`. [USGS Products](https://ghsc.code-pages.usgs.gov/hazdev/pdl/userguide/products/), [GeographicLib](https://geographiclib.sourceforge.io/geod.html), [USGS GeoJSON](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson_detail.php).

**QA:** 117 Python tests, seven jsdom scripts, HTTP smoke with all eight routes, signed passport self-check, 45 opaque contrast-pair checks. A two-coordinate Point stays mappable with unreported depth = `null`; it never receives an imputed depth. The browser executable is missing in this runtime: screenshot viewport and device overflow checks are **not certified**. Existing validator includes a runnable Playwright matrix for later user-run real Chromium. No new global earthquake claims, USGS attestation, user-study result, successful Devpost submission, or certified accessibility result is claimed.
