# Scope

RegLedger **reads and records**. It does not judge. The line between the two is
the design principle of this repository, not an accident of what happened to be
published.

To be precise about where the line runs: choosing which source to open, grading
its accessibility (T0–T4), and stating what an empty result means (`null_means`)
are judgements *about sources* — reading methodology, and they are in scope.
Judgements *about the counterparty* — risk weights, scores, verdict wording —
are not.

This repository is a selective export focused on reading and recording
counterparty-relevant public data. It includes:

- Registry connectors: per-jurisdiction playbooks describing HOW to query
  official and public sources (`data/playbooks/`, `tools/jurisdiction.py`,
  `tools/coverage.py`, `tools/run.py`, and the source-specific connectors
  such as `tools/bopa.py`).
- An evidence ledger schema for tracing every recorded fact back to its
  source (`docs/EVIDENCE_LEDGER_SCHEMA.md`).
- Jurisdiction detection from identifiers: tax IDs, registration numbers,
  VAT prefixes, IBANs, and company-form suffixes (`tools/jurisdiction.py`,
  `tools/uscc.py`).
- A coverage model distinguishing jurisdictions with a working route from
  those with only a declared capability (`docs/COVERAGE_MODEL.md`,
  `tools/coverage.py`).
- Sanctions-list matching against locally held list files
  (`tools/sanctions.py`).

What is deliberately out of scope:

- Risk scoring rules and weights.
- Report content or templates for end clients.
- Any actual sanctions or offshore datasets — these must be downloaded
  separately; see `data/offshore/SOURCE.md` and `data/sanctions/SOURCE.md`.
- Any pricing or commercial process.
