# Sanctions lists dataset

The sample files in `samples/` contain **organizations, vessels and other
legal entities only — no individual persons** (no natural-person names,
dates of birth, or passport/ID numbers). They exist solely as a positive
control for the parser (`tools/sanctions.py --selftest`), not as an example
of what a real screening list contains.

## Sample data (checked into this repository, in `samples/`)

The files below live in `data/sanctions/samples/` and are **SAMPLE DATA**,
not full sanctions lists. Each sample file carries a `# SAMPLE DATA` marker
on its first line and holds a small number of genuine, publicly known
designated names — enough for `tools/sanctions.py --selftest` to run out of
the box right after cloning, so the tool is not dead on arrival before
anyone has downloaded the real lists. Samples are NOT a substitute for
screening: do not use them for any actual due-diligence check. `--selftest`
prints a `SAMPLE DATA — download full lists per SOURCE.md` warning whenever
it detects the marker.

- `samples/OFAC_SDN.CSV`
- `samples/OFAC_ALT.CSV`
- `samples/OFAC_CONS_PRIM.CSV`
- `samples/OFAC_CONS_ALT.CSV`
- `samples/EU_FSF.csv`
- `samples/US_CSL.csv`
- `samples/UK_FCDO.csv`
- `samples/EU_ANNEX_IV.csv`
- `samples/CH_SECO.csv`
- `samples/UN_CONSOLIDATED.csv`
- `samples/AU_DFAT.csv`
- `samples/MANIFEST.json` — snapshot metadata; sample rows are stamped
  `"SAMPLE"` instead of a real snapshot date.

`tools/sanctions.py` picks the directory automatically: if `data/sanctions/`
(this directory, not `samples/`) holds at least one full list file, it uses
that; otherwise it falls back to `data/sanctions/samples/` and prints the
SAMPLE DATA warning.

## Full lists — where to get them

For real screening, download the current, full versions of each list
directly from the issuing authority and place the file **directly in
`data/sanctions/`** (not in `samples/`), under the exact filename
tools/sanctions.py expects — same name as the matching sample file above:

- **OFAC SDN List and Consolidated (Non-SDN) List** — US Treasury Office
  of Foreign Assets Control (OFAC) sanctions list service. Covers
  `OFAC_SDN.CSV`, `OFAC_ALT.CSV`, `OFAC_CONS_PRIM.CSV`, `OFAC_CONS_ALT.CSV`.
  Reuse terms: US federal government work product, public domain (17 U.S.C.
  § 105); no license needed.
- **EU Financial Sanctions Files (FSF)** — European Commission's
  consolidated financial sanctions list. Covers `EU_FSF.csv`.
  Reuse terms: EU open data reuse policy (Decision 2011/833/EU), reuse
  permitted with attribution — check the site's terms.
- **US Consolidated Screening List** — US International Trade
  Administration, combining the Commerce Entity List, Denied Persons
  List and related lists. Covers `US_CSL.csv`.
  Reuse terms: US federal government work product, public domain (17 U.S.C.
  § 105); no license needed.
- **UK Consolidated List of Financial Sanctions Targets** — UK Office of
  Financial Sanctions Implementation (OFSI), part of HM Treasury. Covers
  `UK_FCDO.csv`.
  Reuse terms: Open Government Licence v3.0 (UK), attribution required.
- **EU Regulation 833/2014, Annex IV** — dual-use/military end-use export
  restriction list published in the Official Journal of the European
  Union. Covers `EU_ANNEX_IV.csv`.
  Reuse terms: EU open data reuse policy (Decision 2011/833/EU), reuse
  permitted with attribution — check the site's terms.
- **Swiss SECO sanctions list** — State Secretariat for Economic Affairs
  (SECO), published via the Swiss State Secretariat's SESAM search
  service. Covers `CH_SECO.csv`.
  Reuse terms: published by the Swiss federal authority for public use;
  check the authority's terms.
- **UN Security Council Consolidated List** — United Nations Security
  Council sanctions committees. Covers `UN_CONSOLIDATED.csv`.
  Reuse terms: UN document, publicly available for reference and
  screening use; check the authority's terms for other reuse.
- **Australia DFAT Consolidated List** — Australian Department of
  Foreign Affairs and Trade, autonomous and UN sanctions regimes. Covers
  `AU_DFAT.csv`.
  Reuse terms: published by the Australian federal authority for public
  use; check the authority's terms.

After downloading, add a `MANIFEST.json` **in `data/sanctions/`** (not
`samples/`) with the real snapshot date (`date_in_file` or `http_date`) and
source URL for each file — see `tools/sanctions.py:load_manifest()` /
`print_dates()` for the expected shape; `samples/MANIFEST.json` is a
template for the format.

`tools/sanctions.py` expects the full-list files and their `MANIFEST.json`
directly in `data/sanctions/`, never in `samples/`. As soon as one full-list
file (any file from `FILES` in `tools/sanctions.py`) appears there, the tool
switches from `samples/` to `data/sanctions/` automatically.
