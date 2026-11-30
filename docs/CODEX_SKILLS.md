# RIVRAQ Codex skills — task routing

**Repo-scoped skills**, automatically discoverable by Codex when the
`rivraq/` Git repository is opened: `.agents/skills/<name>/SKILL.md`.
They are part of this project; they are **not** personal skills installed
globally in a user's Codex profile.

| Skill | Invoke in Codex | Trigger | Deliverable |
| --- | --- | --- | --- |
| `rivraq-scientific-audit` | `$rivraq-scientific-audit` | New ComCat source, dataset, formula, Claim Engine rule, Passport, held-out accuracy claim | Replayed source provenance, explicit event/version denominator, evidence ledger and falsification tests |
| `rivraq-visual-qa` | `$rivraq-visual-qa` | Layout, map, planet, mobile, RTL, keyboard, motion, judge-demo visual testing | Actual screenshots + route/viewport logs, defects sorted by user impact, PASS/FAIL/BLOCKED gate |

## How to request work

**Scientific audit task:**

> `$rivraq-scientific-audit` Audit this change against the frozen actual
> source archive. Distinguish observed facts, unsupported assumptions and
> synthetic fixtures; show the exact negative regression before editing.

**Visual quality task:**

> `$rivraq-visual-qa` Test all eight routes in Arabic and English on mobile
> and desktop viewport matrix, include maps, 3D hero, reduced motion and
> keyboard focus. Show screenshots and fix high-severity defects. A missing
> Chromium is a blocker, not a pass.

**End-to-end release task:**

> Read `AGENTS.md` and the handoff. Run the Codex QA command and archive
> checks; review the diff. List what was genuinely tested, what was blocked,
> and which human/competition gates remain incomplete. Do not submit to
> Devpost or publish any private capture without my explicit instruction.

## Do not create redundant skills

Small one-off changes belong in the task prompt. Durable repository policy
belongs in `AGENTS.md`. Task-specific procedural guidance belongs in one of
the two concise skills above. The source of detailed scientific and browser
acceptance requirements remains `CODEX_PROJECT_HANDOFF.md` and
`CODEX_TEST_PLAN.md` respectively.
