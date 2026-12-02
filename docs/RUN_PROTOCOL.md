# 28 — RUN PROTOCOL: STEP STATUSES, THE RUN CASE FILE, ALGORITHM VERSION
> **Mandatory.** No report is issued without a closed run case file.
> Tool — `tools/run.py`. Routes — `data/playbooks/<ISO2>.json`. Report wording is out of scope for this repository (see `SCOPE.md`).

---

## 1. TWO VOCABULARIES WE USED TO CONFLATE

They **must not** be collapsed into one. This was a quiet hole in the method.

| Vocabulary | What it states | Who sees it |
|---|---|---|
| **Step status** | what the operator did and what the source answered | internal, lives in the run case file |
| **Fact status** | what we assert about the counterparty | client-facing, lives in the report |

A report lies exactly when an unperformed step turns into a negative finding.

## 2. SIX STEP STATUSES

| Status | What happened | Mandatory fields |
|---|---|---|
| `DONE_FOUND` | the source answered, a match exists | source · date · artifact |
| `DONE_EMPTY` | the source answered, no matches | source · date · **control** · queries |
| `SOURCE_UNAVAILABLE` | CAPTCHA, login wall, geo-block, timeout, 403, empty page under code 200 | the live reason |
| `SOURCE_CHANGED` | the address moved, the form was rebuilt, search behaves differently than in the algorithm | exactly what changed |
| `NOT_DONE` | the step was not performed | why, and whose move is next |
| `NOT_APPLICABLE` | the step doesn't apply to this entity or tier | the basis |

⛔ **The main rule, now machine-checked:**
`DONE_EMPTY` **is invalid without a filled-in control field.** An empty result without a
positive control is `SOURCE_UNAVAILABLE`, not an absence of information.
`tools/run.py --check` rejects a case file where this is violated.

## 3. TRANSLATION INTO REPORT LANGUAGE

| Step status | Fact status in the report |
|---|---|
| `DONE_FOUND` | **FOUND** |
| `DONE_EMPTY` | **NO MATCHES** — recorded with the pack's `null_means` semantics, never as "clean" |
| `SOURCE_UNAVAILABLE` · `SOURCE_CHANGED` | **NOT OBTAINED** + reason |
| `NOT_DONE` | **NOT OBTAINED** — and this is a **run defect**, not a property of the jurisdiction |
| `NOT_APPLICABLE` | **NOT CHECKED** with a basis |

The translation is one-directional: from step status to fact status. Never the other way around.

## 4. THE RUN CASE FILE

```bash
python tools/run.py --new --id <ID> --jur Turkey --tier full
python tools/run.py --check runs/<ID>/run.md
```

`runs/<ID>/run.md` contains:

- **the entity's jurisdiction and how it was determined** (output of `jurisdiction.py --recognize`);
- **the algorithm version**: file name, content fingerprint, file date. The fingerprint is what
  answers, a year from now, "which procedure did you work under";
- **the jurisdiction's readiness level** as of the run date;
- **every route step**, with its status, source, date, control, and artifact.
  The control and the "what does zero NOT mean" formula are **taken from the pack** — the
  operator doesn't have to recall them. An unfilled `TO RUN:` placeholder does not count as a control;
- **risk direction**: the client pays, or the client is paid.

⛔ A report is not issued until `--check` passes. This is not a formality: **the run case file
is what we defend in a dispute**, the report is only its summary.

## 5. ALGORITHM VERSION IN THE CLIENT REPORT

The header of the client report carries a line of the form:

> Performed per algorithm `TR` version `a1b2c3d4` dated 11.08.2026.

Why: a year from now the client will compare two reports and see a discrepancy. Without a
version it is impossible to tell **a change in the world** apart from **a change in our
method**, and the entire dispute is lost.

## 6. STALING

Every algorithm step carries the date of its last live verification. A step older than its
axis's re-verification period is marked in the case file as `SOURCE_CHANGED` until it is
performed again. **Silently using a stale step is forbidden** — that is exactly how a report
ends up looking fresh while citing a registry that closed a year ago.

## 7. HOW AN ALGORITHM ENTERS THE DATABASE

Not after an order. **After a live run with a positive control.**

```
live source verification with a positive control (see `CONNECTOR_SPEC_TEMPLATE.md`)
   -> the jurisdiction's row in data/jurisdictions.csv is switched to VERIFIED
   -> pack data/playbooks/<ISO2>.json is written, checked with --check
   -> the coverage showcase python tools/jurisdiction.py --card shows the country as usable
```

Skipping any link in the chain means a guess has slipped into the method database.
