# PER-JURISDICTION ALGORITHM DATABASE: A SINGLE LAYER
**Created 2026-08-10 · Layers merged into one on 2026-08-12 · State section updated 2026-09-03**

> ⚠️ **What changed on 12.08.2026.** Before that date the database existed in two unmerged forms:
> packs `data/playbooks/*.json` (the route) and files `jurisdictions/*.md` (the map, generated
> from the availability matrix). The second layer was built without knowing about the first.
> **The layers have been merged: there is now a single source of truth — the pack.** The
> human-readable view is generated from it.

---

## 1. ONE SOURCE, ONE OWNER

| What | Where | Who owns it |
|---|---|---|
| **Route** — exactly how, by whom, at what cost, with which control | `data/playbooks/<ISO2>.json` | `tools/playbook.py` |
| **Human-readable view** — generated, not hand-edited | `jurisdictions/<ISO2>.md` | `tools/playbook.py --build-md` |
| **Axis availability map** — what is obtainable in the country in principle | `data/jurisdictions.csv` | `tools/coverage.py` |
| **Country recognition and readiness showcase** | — | `tools/jurisdiction.py` |
| **Route execution** — the run's case file | `runs/<ID>/run.md` | `tools/run.py` |

**The map does not replace the route.** Knowing that the identity axis is open in Turkey is
useless without also knowing that the HTML disclosure page and its attached PDF disagree on
the company name.

⛔ **No pack — the country is not usable.** For a country without a pack, `jurisdiction.py --algo`
prints exactly this in plain text and points to the capability declaration.

```bash
python tools/playbook.py --check            format of all packs
python tools/playbook.py --algo TR          country route
python tools/playbook.py --build-md         regenerate the human-readable view
python tools/playbook.py --controls TR      control subjects only
python tools/playbook.py --coverage         which countries have a route
python tools/playbook.py --stale            packs due for re-verification
python tools/playbook.py --selftest         validator self-check
```

---

## 2. WHAT EACH STEP CARRIES — AND WHY EXACTLY THAT

| Field | Why it exists, in short |
|---|---|
| `axis` | which of the nine axes the result relates to |
| `source` | exactly what is being opened |
| `actor` | `auto` · `operator` (CAPTCHA, login, rendering) · `local` (an in-country operator) · `subject` (supplied by the counterparty itself) |
| `auth` | `none` · `captcha` · `account` · `egov` · `paid` — **the barrier type determines what removes it**: a human, or money |
| `geo` | accessible from the EU, geo-blocked, intermittently responsive |
| `cost` | zero, or a specific amount — otherwise the order estimate doesn't add up |
| `yields` | what the source actually returns, not what is said about it |
| **`control`** | **the control subject**: a known-present object run through the same source |
| **`null_means`** | ⭐ **what an empty result does NOT mean** — the single most valuable field in the whole database |
| `traps` | traps found live: date windows, popups, moved addresses |
| `legal_basis` | the basis for access, when it isn't obvious |

### Why `null_means` matters more than anything else

A report lies not when the source lied, but when **an empty response is read as the absence
of a fact.** This field forces us to write, in advance, exactly what a zero means for this
specific source. Examples from live packs:

- an account list: "the account may have been opened after the requested date" — not fraud;
- China's medical-device database: "absence means absence of a record in **this** database,
  not absence of device registration";
- Polish courts: "a public search over pending cases **does not exist**."

### The control rule

A step of type `search`, `query`, or `lookup` **must** carry a control subject — the validator
rejects a pack without one. A step of type `offline` or `read` need not: there is nothing to
search there and a false negative is impossible.

⚠️ A delegated step also carries a control. If the source is closed and an in-country operator
does the work, the control becomes a requirement placed on them: attach the output for a
known-existing entity alongside the output for the entity being checked.

---

## 3. PACK-LEVEL SECTIONS

| Section | What goes in it |
|---|---|
| `identity_rules` | cross-checking identifiers against each other, **before** contacting sources |
| `verify_endpoints` | where a document's or number's authenticity is verified |
| `windows` | ⭐ **seasonal windows**: a source published one week a year looks like "nothing found" the rest of the time |
| `mirrors` | where this country is visible from someone else's data: US customs, antitrust rulings, statements of a listed parent company |
| `derivations` | deriving numbers from norms when financial statements are closed |
| `demandables` | what to demand from the counterparty itself instead of an unavailable source |
| `closed` | what no one can obtain — the honest boundary |

---

## 4. STATE OF THE DATABASE AS OF 03.09.2026

16 packs: `AB AD AM AZ CN LI NL PK PL RU SA SC SG TR VN` plus the global pack `ZZ`
(sanctions, document checks, domain and payment-account checks that apply everywhere).
`python tools/playbook.py --check` reports **297 steps, 257 with a control subject and 40 with
a `control_plan`** — the exact numbers are printed by the tool, not maintained here.

Only countries with a pack have a route. For every other country the capability declaration
lives in `python tools/coverage.py <ISO2>`, and `jurisdictions/*.md` exists only for packs
(the files are generated; hand edits are overwritten).

Language: packs `ZZ`, `NL`, `PL` are in English; the other 13 are still in Russian — see
`README.md`, "Language status".

---

## 5. HOW TO ADD A COUNTRY

```
1. live source verification with a positive control     -> CONNECTOR_SPEC_TEMPLATE.md
2. the row in data/jurisdictions.csv is switched to VERIFIED
3. pack data/playbooks/<ISO2>.json
4. python tools/playbook.py --check --build-md
5. the country appears in the showcase python tools/jurisdiction.py --card
```

Skipping any link in the chain means a guess has slipped into the method database.

**What must not be written into a pack:** an address named by the model and not opened live;
a step without a statement of what removes the barrier; a search step without a control
subject; a `null_means` wording of "no data" instead of explaining what exactly the zero
does not mean.
