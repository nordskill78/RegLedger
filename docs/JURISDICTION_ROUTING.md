# JURISDICTION RECOGNITION PROTOCOL
> **Mandatory.** Runs first upon receiving any data about a legal entity —
> before fixing identity, before the capability declaration, before any call to a source.
> Phase `P2` of the verification pipeline (jurisdiction detection precedes any source query). Tool — `tools/jurisdiction.py`.

---

## 1. WHY THIS IS A SEPARATE PHASE

The method is global, the data is local. The identifier format, the set of open axes, whether an
account register exists, and even the meaning of the word "extract" all differ by country. **Until
it's settled whose rules we're checking under, any call to a source is guesswork.**

The second reason matters more than the first. The entity's jurisdiction and the payment's
jurisdiction are **different quantities**, and it is precisely their divergence that is where money
gets lost. The protocol separates them from the very start.

---

## 2. COMMAND

```bash
python tools/jurisdiction.py --recognize --id <reg. number> --vat <VAT number> --iban <account> --name "<name>" --address "<address>" --domain <site> --phone <phone>
```

Pass **everything you have**. The more signals, the sooner a conflict surfaces.
No argument is mandatory, but a result without a strong signal does not count as a verification.

---

## 3. THREE NON-NEGOTIABLE RULES

### 3.1. Only a registry identifier or an official document determines the entity's jurisdiction

| Signal | Weight | Why |
|---|---|---|
| Registration number with a matching checksum | **STRONG** | verifiable math, a forgery gets rejected |
| VAT number prefix | **STRONG** | structural, assigned by the state |
| Country in the address | MEDIUM | the address is written by the counterparty itself |
| Legal form in the name | WEAK | `GmbH` is DE, AT, or CH; `Ltd` is dozens of countries |
| Domain zone, phone code | WEAK | can be bought in any country in the world in minutes |

**Weak signals do not choose a jurisdiction even all together.** Voting is prohibited:
three weak signals pointing to the same country are still just a hypothesis.

### 3.2. The account determines the PAYMENT's jurisdiction, not the entity's

An account in a different country is legal and happens all the time. But:

> **A divergence between the entity's jurisdiction and the payment's jurisdiction must be
> explained by the counterparty BEFORE the money is transferred, and the account holder must
> match the registered name.**

A jurisdiction match does **not** prove account ownership. Ownership is a separate axis.
The tool additionally checks the account's checksum: a checksum that doesn't add up means
a corrupted or fabricated detail, and is a finding in its own right.

### 3.3. A conflict of strong signals is a stop, not a choice

Two strong signals pointing to different countries are **not** a data-entry error. It's either
two different entities, or a substituted detail. A human resolves it, and the decision is logged
in the order log.

---

## 4. FOUR POSSIBLE VERDICTS

| Verdict | Condition | What to do |
|---|---|---|
| **DETERMINED** | exactly one strong signal | proceed to the `data/playbooks/<ISO2>.json` route and work by it |
| **CONFLICT** | strong signals diverge | ⛔ stop, a human decides, logged |
| **HYPOTHESIS** | no strong signal, medium signals don't conflict | ⛔ verification has not begun; request an extract with the registration number |
| **UNDETERMINED** | no signals, or they conflict | ⛔ same requirement to the counterparty |

**Only `DETERMINED` opens the next step.** The other three are stop states, and work can
already happen within them: document forensics and sanctions lists don't depend on jurisdiction.

---

## 5. WHAT HAPPENS AFTER DETERMINATION

```bash
python tools/jurisdiction.py --algo <ISO2>                          country route
python tools/coverage.py <ISO2>                                    capability declaration
python tools/playbook.py --controls <ISO2>                         control subjects
python tools/run.py --new --id <#> --jur <ISO2> --today YYYY-MM-DD  open the case file
```

The country algorithm is executed **step by step, top to bottom.** A step that was not
performed is marked as not performed — silently skipping it is forbidden.

---

## 6. WHERE THE ROUTE LIVES

**One source: `data/playbooks/<ISO2>.json`.** It answers "exactly how, by whom, at what
cost, with which control subject" and — crucially — **what an empty result does NOT mean.**

`jurisdictions/<ISO2>.md` is the **generated** human-readable view of the pack; edits to it
get overwritten. `tools/playbook.py` owns both:

```bash
python tools/playbook.py --check              format of all packs
python tools/playbook.py --build-md            regenerate the human-readable view
python tools/playbook.py --controls <ISO2>     control subjects only
python tools/playbook.py --stale               packs due for re-verification
```

⛔ **No pack — no route, and the country is not usable.** The `data/jurisdictions.csv` matrix
says what is **obtainable** in the country (the map), but is silent on **how** (the route).
Working from the map alone is not allowed: `python tools/jurisdiction.py --algo <ISO2>`
prints exactly that for a country without a pack.

**Order in which a country becomes usable:**

```
live source verification with a positive control (see `CONNECTOR_SPEC_TEMPLATE.md`)
   -> the row in data/jurisdictions.csv is switched to VERIFIED
   -> pack data/playbooks/<ISO2>.json
   -> python tools/playbook.py --check --build-md
   -> the country appears in the showcase tools/jurisdiction.py --card
```

## 7. POSITIVE CONTROL OF THE TOOL ITSELF

```bash
python tools/jurisdiction.py --selftest
```

Sixteen controls (count per `--selftest`, 02.09.2026; the first ones are listed below): reference
accounts pass, a corrupted one fails; a reference Chinese unified code passes, a corrupted one
fails; a strong signal overrides a weak one; a conflict of strong signals halts routing;
weak signals alone never assign a jurisdiction; a non-standard VAT prefix is read correctly;
a divergence between entity and payment is surfaced.

**Extension rule:** a new checksum is added to the tool **only after a positive control on a
real number.** An algorithm pulled out of thin air or out of a model's answer does not go into
the tool — it creates false negatives that no one notices.
