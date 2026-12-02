# RegLedger

**Open infrastructure for verifying a business counterparty against public registers — deterministic, source-first, reproducible.**

Every year small businesses across Europe pay invoices to companies they have never met, and thousands of people buy a bar, a shop or a workshop from a seller they know only from a listing. The public record that could protect them — company registers, insolvency lists, sanctions lists, bank-account registries, property and licence registers — exists, but it is scattered across 27 jurisdictions, 24 languages and hundreds of portals with different access rules. RegLedger turns that record into infrastructure: it knows which register to open for a given identifier, how to read it, what an answer proves, and how to record the evidence so that anyone can re-check it.

RegLedger is the open registry-reading layer behind **[Provenance Diligence](https://provenancediligence.com)** — a due-diligence service for small-business acquisitions — extracted and published so that the reading of public records is shared infrastructure rather than one company's asset. The same author published an open dataset on the Spanish business-transfer market with a DOI ([10.5281/zenodo.22046626](https://doi.org/10.5281/zenodo.22046626)); this repository continues that practice with code.

![RegLedger in the terminal: coverage summary, IBAN routing, pack controls, sanctions selftest](docs/demo.gif)

**What exists today**

| | |
|---|---|
| **90 jurisdictions** mapped across 9 verification axes | `data/jurisdictions.csv` · `tools/coverage.py` |
| **16 verification routes** ("packs") with **297 documented steps**, **257 of them with a positive control** | `data/playbooks/` · `tools/playbook.py` |
| **14 jurisdictions verified live**, positive controls passed on the real registers | `tools/coverage.py --summary` |
| **8 tools**, Python standard library only, **6 built-in self-tests**, CI on every push | `tools/` · `.github/workflows/` |
| Identifier checksums for **IBAN, Chinese USCC, Vietnamese tax code, Turkish VKN, Korean BRN, Taiwanese UBN, Andorran NRT** | `tools/jurisdiction.py` · `tools/uscc.py` |
| Evidence-ledger schema and a run-file checker that refuses an unverified "clean" result | `docs/EVIDENCE_LEDGER_SCHEMA.md` · `tools/run.py` |

Written and tested in live counterparty checks across Europe, Asia and the Middle East; every route carries the date it was last verified against the real source.

```bash
git clone https://github.com/nordskill78/RegLedger && cd RegLedger
python tools/coverage.py --summary                                   # coverage across 90 jurisdictions
python tools/jurisdiction.py --recognize --vat PL5252445274 --iban DE89370400440532013000
python tools/playbook.py --algo NL                                   # the verification route for the Netherlands
```

No pip dependencies — Python 3.10+ standard library only. Connectors that need external datasets (sanctions lists, the offshore-leaks export) ship with sample data or a `SOURCE.md` and say so explicitly.

## How it works

| Component | Tool | What it does |
|---|---|---|
| **Jurisdiction detector** | `tools/jurisdiction.py` | Takes an identifier — company number, VAT id, IBAN, SWIFT/BIC, phone, domain — and resolves which country issued it and which register to open. Validates checksums where the format has one and stops on ambiguity instead of guessing. Separates the *entity's* jurisdiction from the *payment's* jurisdiction and flags a mismatch — the pattern behind most invoice-fraud losses. |
| **Jurisdiction packs** | `data/playbooks/*.json` + `tools/playbook.py` | Per-country verification routes: which source, what it yields, who can access it (open / CAPTCHA / account / paid), from where (geo-blocks), what it costs, **what an empty result means**, and the traps found in live use. Schema-validated; rendered to readable pages with one command. |
| **Evidence ledger / run file** | `tools/run.py` + `docs/EVIDENCE_LEDGER_SCHEMA.md` | A run file records each step of a check with status, source, control and artifact. The checker rejects an empty result without a control, a placeholder left unfilled, or a finding without an artifact — a "clean" record cannot be produced by skipping steps. |
| **Coverage model** | `tools/coverage.py` + `data/jurisdictions.csv` | 90 jurisdictions × 9 axes (existence and identity, registry status, legal owners, beneficial owners, financial statements, insolvency and enforcement, litigation, bank-account ownership, licences and regulated status), each graded T0 (open, free, machine-readable) to T4 (closed by law), with a verification depth per row. |
| **Sanctions matching** | `tools/sanctions.py` | Name search over local copies of the public sanctions lists (OFAC, EU, UN, UK, CH, AU, US CSL). Ships with organisation-only sample files so it runs right after `git clone`; full lists per `data/sanctions/SOURCE.md`. |
| **Offshore-leaks connector** | `tools/offshore.py` | Reader for the ICIJ Offshore Leaks CSV export (entities, officers, intermediaries, relationships). Dataset fetched separately — `data/offshore/SOURCE.md`. |
| **Chinese USCC** | `tools/uscc.py` | Checksum and structure of the 18-character Unified Social Credit Code; parses the registering authority and administrative division. |
| **Andorra gazette connector** | `tools/bopa.py` | Search and fetch from the official gazette (BOPA) through its own public search endpoint. |

## The rule that makes results reproducible

**A claim about a source is accepted only with a positive control** — a publicly known entity the source *must* return. Without it an empty result proves nothing: the register may be down, geo-blocked, rate-limited, or silently returning a default page; several packs document exactly such cases caught live. All six `--selftest` commands work this way, the run-file checker enforces it, every pack step carries a `control` or a `control_plan`, and `CONTRIBUTING.md` requires it of every contribution.

## Coverage

```
COVERAGE SUMMARY — 90 jurisdictions in the registry

VERIFIED    14 — verified live — sources opened by us, positive control passed
SOURCED     30 — sourced — confirmed by an official source; live control scheduled
PARTIAL      8 — partially verified — key axes checked live, the rest profiled by legal family
ASSUMED     38 — profiled — mapped from the legal-family profile, live verification pending
```

Printed by `python tools/coverage.py --summary`. The four levels are the verification ladder of the project: a jurisdiction enters as a legal-family profile, gains sources, then a live positive control, and only then is cited as verified capability. Moving rows up this ladder is the core of the funded work plan below.

## Jurisdiction packs

`AB AD AM AZ CN LI NL PK PL RU SA SC SG TR VN` plus `ZZ` — the global pack (sanctions, document checks, domain and payment-account checks that apply everywhere).

Each pack is a JSON route: `identity_rules` → `steps[]` (each with `source`, `actor`, `auth`, `geo`, `cost`, `yields`, `null_means`, `control`, `traps`) → `verify_endpoints`, `windows`, `mirrors`, `derivations`, `demandables`, `closed`.

```bash
python tools/playbook.py --algo NL        # route for the Netherlands
python tools/playbook.py --controls PL    # the positive controls of the Poland pack
python tools/playbook.py --check          # validate all packs
python tools/playbook.py --build-md       # regenerate jurisdictions/*.md
```

Code and documentation are in English. Packs are being translated from the language they were written in during live use: `ZZ`, `NL`, `PL` are in English, the remaining 13 (and the free-text `note` column of the coverage registry) are in Russian and are work item 2 of the plan below.

## Recording a check

```bash
python tools/run.py --new --id 2026-001 --jur NL --today 2026-09-03   # creates runs/2026-001/run.md from the pack
# ... fill in each step: status, source, control, artifact ...
python tools/run.py --check runs/2026-001/run.md                       # releases only a fully controlled run
```

`--today` is mandatory by design: a run file carries the date it was produced, so it can be reproduced. Statuses are a closed set — `DONE_FOUND`, `DONE_EMPTY`, `SOURCE_UNAVAILABLE`, `SOURCE_CHANGED`, `NOT_DONE`, `NOT_APPLICABLE` — each mapped to what may be stated as a fact. See `docs/RUN_PROTOCOL.md`.

## Scope by design

RegLedger reads and records. It does not score, weigh or issue verdicts — those belong to whoever runs a check, and keeping them out is what makes the toolkit a public good rather than a product: the method of *reading* public records is shared infrastructure; the judgement built on top of it is not the toolkit's business. See `SCOPE.md`.

## Data

- `data/sanctions/samples/` — organisation-only sample files (real public designations, `# SAMPLE DATA` marked) so the tool works after `git clone`; `tools/sanctions.py` switches to full lists automatically once they are placed in `data/sanctions/`. Sources and reuse terms: `data/sanctions/SOURCE.md`.
- `data/offshore/` — `SOURCE.md` points to the ICIJ Offshore Leaks Database CSV export (ODbL / CC BY-SA, cite ICIJ). The connector reports a missing dataset with a clear message.
- `data/jurisdictions.csv` — the coverage registry (semicolon-separated, UTF-8).
- `data/authorities/` — the GLEIF Registration Authorities List (1,138 registers, snapshot of 2026-10-05) with a reachability map: which register websites open from Portugal and which only from their own country. Reachability only, not verification of content; read `data/authorities/SOURCE.md` first.
- `runs/` — your run files; ignored by git.

## Work plan

Every item below is delivered as verification artefacts — run files, dated positive controls, source responses — not as text. That is what makes the plan auditable.

1. **Spain and Portugal, verified live** — every source opened, positive controls run, traps recorded; packs `ES` and `PT` with run files and artefacts, plus a documented map of limitations (no RDAP for `.es`/`.pt`, EU-level search closed to machines).
2. **13 packs re-verified and released in English** — each pack's controls re-run against the live source with a fresh date, then published in English under the same schema validation; translation as an act of verification.
3. **Evidence-ledger validator and connectors ES/PT/PL** — a record validator enforcing the schema (closed `retrieval_method` set, mandatory `content_check`, `not_retrieved` as a first-class record) and connectors written to the pack specifications, each shipped with its positive control.
4. **Coverage depth** — 20 profiled rows of the coverage registry promoted to VERIFIED by opening the registers and passing controls; a mechanical consistency check between the registry and the packs.
5. **Documentation, examples, community** — contributor guide, worked run-file examples, packaging and release.

## Checks

```bash
python tools/jurisdiction.py --selftest
python tools/uscc.py --selftest
python tools/playbook.py --selftest && python tools/playbook.py --check
python tools/run.py --selftest
python tools/sanctions.py --selftest
python tools/coverage.py --selftest
```

These six, plus `playbook.py --check` over all packs, run in CI (`.github/workflows/selftest.yml`).

## Provenance of this repository

RegLedger applies its own rule to itself: every substantive artefact here has a
human origin that can be pointed to.

- **Jurisdiction packs, the coverage registry, the schemas and every design
  decision** (positive-control rule, `null_means` semantics, the T0–T4 grading,
  "reads but does not judge") come from live counterparty checks run by the
  author in 2026 — registers opened by hand, controls run, traps recorded with
  dates.
- **The Python tools** are a thin standard-library layer around that knowledge.
  They were drafted with an LLM-based coding assistant under the author's
  direction and review, then translated and cleaned the same way; the author is
  accountable for every line and can explain every decision.
- **Work funded by grants** is delivered as verification artefacts (run files,
  source responses, dated controls) and, for code, by named human contributors;
  commits that carry generated code say so in the commit message.

No language model is part of the toolkit: everything it does is deterministic
and reproducible from public sources.

## Contributing and licence

See `CONTRIBUTING.md`. MIT — see `LICENSE`.
