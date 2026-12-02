<!-- generated from data/playbooks/PL.json — DO NOT EDIT BY HAND -->
# VERIFICATION ROUTE — Poland (PL)
> This file is **generated** from `data/playbooks/PL.json`. Make edits in the pack,
> then run `python tools/playbook.py --build-md`. Manual edits here are wiped out.

**Pack verified:** 2026-08-13

The first country brought to a sellable state. Live case (not published). The product's only showcase: the state publishes a list of bank accounts, and matching the account from an invoice gives a binary answer.

## Identity cross-check — before querying sources

- A Polish entity has three independent numbers: the court registry number (KRS, 10 digits), the tax number (NIP, 10 digits) and the statistical number (REGON, 9 or 14 digits). Identity is fixed by KRS, never by name.
- The EU VAT payer number is built as PL + NIP with no separators. A discrepancy between the NIP in the document and the prefix on the invoice is a signal before work even begins.
- A statistical number older than the company's registration date is not an anomaly: when a partnership converts into a company, the tax and statistical numbers carry over. Verified on a live case (not published) — the REGON year is decades older than the company's registration date.

---

## Route

### Step `pl-krs-registry` — State court registry (KRS), official interface of the Ministry of Justice

| | |
|---|---|
| axis | `a1_identity` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | existence and current status · full history of changes with dates · registered address · management board composition and representation rules · share capital · composition of members of a limited-liability company · the entity's origin in case of conversion |
| **control** | any large Polish company by its KRS number — the output must contain dozens of history entries |
| ⛔ an empty result does NOT mean | An empty result for an existing number means an interface failure, not the entity's absence. Search by name returns empty routinely: search by number only. |

⚠️ **Trap.** Full disclosure of members is mandatory only for a stake of 10% or more; a holder of a smaller stake does not appear in the registry. In the live case, more than 90 out of 100 shares were publicly disclosed, the rest are closed by the statutory threshold — this is not concealment.
⚠️ **Trap.** The representation rule changes over time: the current version does not answer the question of who was entitled to sign a document on a past date.

### Step `pl-whitelist-accounts` — State list of VAT payers with bank accounts

| | |
|---|---|
| axis | `a8_bank_account` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | list of the entity's bank accounts on the requested date · VAT payer status and registration date · binary answer: whether a specific account belongs to this entity |
| **control** | any active Polish company by NIP — the list must return at least one account and payer status |
| ⛔ an empty result does NOT mean | Absence of a specific account in the list does not prove fraud: the account could have been opened later than the requested date, or belong to a foreign branch. It does prove that on that date the state did not have this account on record for the entity. |

⚠️ **Trap.** ⭐ THE LIST IS HISTORICAL. The query is made for the DATE OF PAYMENT, not for today. An answer of "everything is fine today" does not answer the question about a past payment.
⚠️ **Trap.** An answer without the query date is not reproducible and does not go into the report.
⚠️ **Trap.** An account with a valid IBAN checksum can belong to anyone: an IBAN calculator does not detect substitution. In the live case, a substituted Portuguese account had a valid checksum.

Legal basis for access: The list is published by the state and open to anyone without login.

### Step `pl-insolvency` — National Debtors Register and the relevant sections of the court registry

| | |
|---|---|
| axis | `a5_insolvency` |
| actor | run by a human — captcha, login, or rendering |
| access | no login · open from the EU |
| cost | 0 |
| yields | insolvency and restructuring information · liquidation records · debt to creditors |
| **control** | a Polish entity known to be under an insolvency procedure — the output must not be empty |
| ⛔ an empty result does NOT mean | An empty result does not mean the absence of debts: the register covers declared procedures, not current payment discipline. |

⚠️ **Trap.** Input fields sit inside an isolated frame: automated input does not go through, an operator is required. An empty result without a control check is invalid.
⚠️ **Trap.** The relevant sections of the court registry cover the same risk and are obtained by machine — use them when the debtors register is unavailable.

### Step `pl-financials` — State financial statements repository

| | |
|---|---|
| axis | `a4_financials` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | filed statements for several consecutive years · independent auditor's opinion where present · the actual filing date |
| **control** | any Polish company obliged to file statements — the repository must return at least one set |
| ⛔ an empty result does NOT mean | Absence of statements for a year does not mean absence of activity: the filing deadline comes with a lag, and part of the forms are filed in simplified form. |

⚠️ **Trap.** ⭐ The actual filing date matters more than the content. In the live case, the 2024 statements were filed many months late — an independent signal invisible in the figures themselves.
⚠️ **Trap.** A decrease in capital stronger than explained by the year's result means a distribution of profit to members. In the live case, distributions continued even in a loss-making year.

### Step `pl-ubo` — State register of beneficial owners

| | |
|---|---|
| axis | `a3_ubo` |
| actor | run by a human — captcha, login, or rendering |
| access | no login · open from the EU |
| cost | 0 |
| yields | beneficial owners with shares · history of changes in the beneficial-owner composition |
| **control** | a Polish company with a known sole beneficial owner — the record must return with history |
| ⛔ an empty result does NOT mean | Public access has been restricted since the 2022 EU Court of Justice ruling. An empty answer means restricted access, not the absence of a beneficial owner. |

⚠️ **Trap.** The beneficial-owner disclosure threshold is a stake of 25% or more. A person with a smaller stake will not appear in the register, and this is lawful.
⚠️ **Trap.** Workaround: the member composition from the court registry covers the same question at a 10% threshold.

### Step `pl-courts` — Public court decision databases

| | |
|---|---|
| axis | `a6_litigation` |
| actor | run by an in-country operative |
| access | no login · open from the EU |
| cost | a local lawyer's service |
| yields | closed cases with a published decision |
| **control** | a Polish entity with a known published decision — the database must return it |
| ⛔ an empty result does NOT mean | ⛔ There is no public search of UNRESOLVED first-instance cases in Poland. An empty result does not mean the absence of disputes and must go into the report as an unverifiable dependency. |

⚠️ **Trap.** Administrative courts publish decisions, first-instance commercial courts do not. In the live case, one administrative case was found and no commercial case, which does not mean their absence.

### Step `pl-licences` — Sector-specific permit and licence registers

| | |
|---|---|
| axis | `a9_licence` |
| actor | run by a human — captcha, login, or rendering |
| access | no login · open from the EU |
| cost | 0 |
| yields | existence of the claimed licence · its term of validity |
| **control** | an entity with a known valid licence in the same sector |
| ⛔ an empty result does NOT mean | The registers are sector-specific and scattered: absence in one does not mean absence of a permit altogether. Check the register matching the claimed activity. |

## Authenticity verification and cross-checks

- The EU VAT payer number is verified by the pan-European confirmation service — the answer is binary and dated.
- The customs number is verified by the pan-European service separately from the tax number.

## Seasonal windows — miss it, wait for the next one

- The bank account list is historical and allows a query for a past date — there is no window, but the answer is tied to the date and is not reproducible without it.

## Mirrors — where this country shows up in someone else's data

- A Polish entity shipping to the US is visible in US customs manifests — address, volume and counterparties, free of charge.
- Participation in EU state-support projects is published separately and gives amounts not found in the statements.

## Deriving numbers from statutes

- A share of equity in assets above 90% with declining revenue does not mean stability but the absence of growth and profit extraction: check the cash flow dynamics separately from capital.

## Documents the counterparty supplies itself

- The register of shares or the notarial deed — discloses members with a stake below the statutory disclosure threshold.
- A self-requested credit bureau report — the only route to credit exposure and encumbrances.
- A representation of no material disputes with liability for inaccuracy — replaces the impossible search of unresolved cases.
- Bank confirmation of the account holder in case of a discrepancy with the list.

## Not obtainable by anyone

- ⛔ Unresolved first-instance commercial court cases — no public search exists.
- ⛔ Credit exposure and encumbrances — available only to the subject itself.
- ⛔ Members with a stake below 10% — below the statutory disclosure threshold.

## Mandatory steps from the shared pack

Run alongside the country's own steps. Definitions — `data/playbooks/ZZ.json`.

| Step | Why in this country |
|---|---|
| `g-tm-office-record` | Address, legal form, country of incorporation and the entity's official nomenclature — from a trademark case at the EU and US offices. The second-strongest address source after the registry, and the only one giving independent confirmation from another jurisdiction. |
| `g-sanctions` | Full list dumps and local verification. Matches by city name and place of birth are screened out separately. |
| `g-domain-age` | Domain registration date, mail records and archived copies. A domain that has outlived the entity itself, and a correspondence domain belonging to another entity, are independent findings. |
| `g-serviced-office` | Check of the stated address for a serviced office and a headcount of entities at the address. |
| `g-lei-resolver` | LEI code, if it exists: links the entity to its parent structure. |
