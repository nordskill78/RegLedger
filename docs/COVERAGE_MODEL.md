# 12 — GLOBAL COVERAGE: HOW THE TOOLKIT CHECKS A COUNTERPARTY IN ANY COUNTRY
**Date: 2026-08-07 · Design requirement: "the toolkit must be able to check any counterparty from any part of the globe, wherever it is possible to obtain information"**

> The requirement is accepted and achievable. Below is exactly how, without promises we won't keep.
> Operational asset: `data/jurisdictions.csv` · tool: `tools/coverage.py`

---

## 0. THE MAIN POINT: WHAT EXACTLY WE ARE MAKING UNIVERSAL

There are two different promises, and they keep getting confused:

| Promise | Achievable? |
|---|---|
| "We will check a counterparty in any country" | **Yes** |
| "We will check a counterparty in any country to the same depth" | **No, and never** |

What's universal is the **method**, not the depth. In Estonia we'll see the beneficial owners; in the UAE we won't, and no one will. The difference between an honest tool and a dangerous one is whether **we tell the requester this upfront, or they find out after.**

**The toolkit's rule, from which the entire construction below follows:**

> **The toolkit never silently returns a thin report.** For any country in the world, the answer consists of three parts: what was checked, what can be obtained in this jurisdiction but was not covered by the current run, and **what no one can obtain**, including us — with a statement of what the requester must demand instead.

This is not a disclaimer or liability protection. It is the one thing that distinguishes us from a directory: **we state the boundary of knowledge, not the illusion of completeness.**

---

## 1. WHY "ANY COUNTRY" IS ALREADY POSSIBLE TODAY

Because two of our strongest checks **do not depend on jurisdiction at all**:

| Check | Depends on the country? | Coverage |
|---|---|---|
| **Document forensics** — forged details in a file | **No.** Works on the file, not the country | **100% of the world, from day one** |
| **Sanctions, restrictive lists, regulator warnings** | **No.** Global consolidated datasets | **100% of the world** |
| Verifying counterparty **statements** | Partially — needs the register of the regulator the counterparty named | Wherever that regulator keeps a public register |
| Identity and status | Yes | ~145–170 jurisdictions have an accessible register |
| Owners, finances, courts, accounts | Yes, strongly | 3 to 60 countries depending on the type |

**This is the answer to the requirement.** A requester checking a counterparty from Paraguay, Vietnam, or Ghana gets an answer on day one — because the document they're holding is checked independently of where their supplier is registered. Depth is then built up according to what that specific state publishes.

---

## 2. TEN AXES OF VERIFICATION

Checking a counterparty is not one action, but ten independent ones. Each has its own availability in each country. The toolkit operates on axes, not on "whole countries."

| Axis | What it establishes | Country-dependent |
|---|---|---|
| **A1** | Existence and identity by registration number | yes |
| **A2** | Current status: active, in liquidation, struck off | yes |
| **A3** | Owners and ultimate beneficial owners | yes, strongly |
| **A4** | Financial statements | yes, strongly |
| **A5** | Bankruptcy and enforcement proceedings | yes |
| **A6** | Litigation | yes, strongly |
| **A7** | **Sanctions, restrictions, regulator warnings** | **no — global** |
| **A8** | **Bank account ownership** | yes, critically |
| **A9** | Verification of claimed licenses and statuses | yes |
| **A10** | **Forensics of submitted documents** | **no — global** |

---

## 3. FIVE AVAILABILITY LEVELS

Each axis in each country sits at one of five levels. This is the only classification the toolkit needs.

| Level | What it means | What the toolkit does |
|---|---|---|
| **T0** | Open machine access: API or bulk export | Automatic, seconds, zero marginal cost |
| **T1** | Open manual access: web form, free | Automatic or semi-automatic, minutes |
| **T2** | Paid access or mandatory registration | On request, with cost passed through |
| **T3** | Only through a local operator — lawyer, agent, gestor | **A paid "close the blind spot" option** |
| **T4** | Does not exist, or closed to everyone | **Declared to the requester as unverifiable in principle** |

**T4 is not a failure — it's a product.** The phrase "no one, including any paid service, can see this company's beneficial owners; here is what you must demand from the counterparty in writing" is worth more than silence.

---

## 4. AXIS A8 — WHERE IN THE WORLD THE STATE PUBLISHES BANK ACCOUNTS

This is our decisive check, and the world is extremely uneven on it. **Confirmed — three countries:**

| Country | Source | Level | Legal leverage |
|---|---|---|---|
| **Poland** | Biała lista podatników VAT | **T0** — API, historical for a past date | Payment above 15,000 zł into an unpublished account: loss of deduction + joint VAT liability |
| **Czechia** | Registr plátců DPH (ADISREG) | **T0** | Payment above 540,000 Kč into an unpublished account: guarantee for someone else's VAT (§ 109) |
| **Slovakia** | Zoznam platiteľov DPH s číslami účtov, Finančná správa | **T0** — XML export, daily update (verified 07.08.2026) | Guarantee for unpaid VAT; accounts are mandatorily reported to the tax authority |

⚠️ **An API for the Slovak list is not confirmed on the official page** — only the XML export is confirmed. Verify when building the connector.

**Everywhere else in the world, axis A8 = T4.** The state does not publish accounts. This is not our weakness but the structure of the world: there are only two substitutes, and neither gives ownership —

- **bank name-to-account matching** (eurozone from 09.10.2025; non-euro countries — until 09.07.2027, and only for euro transfers): answers "matches / doesn't match," not "whose account is it";
- **confirmation via an independent channel**: calling the number from the register, not from the letter.

**Practical consequence:** in three countries we give a binary answer that no one else has. Elsewhere — we honestly say a binary answer doesn't exist, and offer a confirmation procedure instead. **These are different outcomes with different effort levels, and the toolkit must distinguish them automatically.**

---

## 5. AXIS A3 — BENEFICIAL OWNERS: THE MAP AFTER THE SHUTDOWN

After the CJEU ruling of 22.11.2022, public access to beneficial-owner registers in Europe collapsed. State as of 2026:

| Level | Who |
|---|---|
| **T1 — fully public** | Estonia, Latvia, Norway, **Poland**; UK (PSC); Canada (federal level, from 01.2024); Nigeria |
| **T1 — new** | Cayman Islands and Turks and Caicos — public registers since 2025; Anguilla, Bermuda, British Virgin Islands expected in 2026 |
| **T3 — legitimate-interest basis** | Most EU countries. Access for obliged entities and persons with a legitimate interest is being expanded in mid-2026 under a new EU package |
| **T4 — closed** | Cyprus, Greece, Netherlands, Slovakia, Italy — access suspended or closed; Gulf states, most of Asia and Africa |

**What this means for the toolkit:** axis A3 is the most volatile in the world. Its state **must carry a last-verified date**, or in a year we'll be confidently lying to the requester.

---

## 6. HOW THE TOOLKIT HANDLES A COUNTRY WE'VE NEVER TOUCHED

The key question raised by the requirement. We cannot pre-build 250 country packs — and shouldn't. Instead, there is a **procedure for resolving an unfamiliar jurisdiction** that brings a new country to working state within hours.

```
Step 1. GLOBAL ANCHOR — always works, before any country specifics
        LEI (GLEIF, 3.02 million active records as of Q1 2026, global)
        VIES — if EU · BRIS — if EU/EEA, 27 countries + IS, LI, NO, real-time query
        OpenCorporates — claims 145–170 jurisdictions
        -> obtain the registration number. IDENTITY IS FIXED BY NUMBER, NOT BY NAME

Step 2. THE COUNTRY'S PRIMARY REGISTER
        a fixed sequence of authoritative register directories
        -> address of the official source

Step 3. POSITIVE CONTROL on the register found
        a known major company of that country must be found
        -> if not found, the register is declared NOT RETRIEVED, not "empty"

Step 4. FILLING IN THE MATRIX ACROSS TEN AXES
        for each axis — a T0..T4 level and the source address

Step 5. CAPABILITY DECLARATION to the requester
        checked / available but not requested / unavailable to anyone + what to demand instead
        T3 -> offer of the "close the blind spot via a local operator" option

Step 6. ENTRY IN THE JURISDICTION REGISTER with a date
        the country stops being unfamiliar. The next requester gets it instantly
```

**Practical meaning of step 6:** each new country is unlocked by the first request that needs it, and comes free to everyone after. Coverage grows from demand, not from a plan. After a hundred requests we have a map of the world built not on our guesses about what's needed, but on what people actually asked for.

---

## 7. THE JURISDICTION REGISTER — AN OPERATIONAL ASSET

File `data/jurisdictions.csv`. One row per country, columns for the level on each axis, a date, and a **verification flag**.

**Three row states, and they must not be mixed:**

| Flag | What it means | How the toolkit behaves |
|---|---|---|
| `VERIFIED` | We opened the source ourselves and ran the positive control | Returns the result as fact |
| `ASSUMED` | The value is taken from the legal-family profile, **not verified by us** | **Returns with an explicit caveat**: "estimate by jurisdiction type, requires confirmation" |
| `UNKNOWN` | Not filled in | Triggers the procedure in section 6 |

⚠️ **This is the single most important point in the whole construction.** The temptation to fill in 250 rows with plausible values is huge, and that is exactly how a product turns into a generator of confident lies. **A row not verified by hand must be marked `ASSUMED` — no exceptions.** As of today, a handful of countries have been verified by hand; everything else is family profiles.

**Legal-family profiles** (the basis for `ASSUMED`): EU/EEA · British common law · US (state level) · offshore centers · Gulf states · developed Asia · Latin America · Africa · CIS and Eastern Europe.

---

## 8. WHAT THE "ANY COUNTRY" REQUIREMENT CHANGES IN THE PRODUCT

Three consequences that must be accepted along with the requirement.

**First. The effort stops being uniform.** A check in Poland is minutes of machine time. A check in the UAE is hours of human work and, possibly, a local operator. Treating them as equivalent misrepresents the second group. **The toolkit must compute the expected effort from the availability matrix, not assume a flat cost.**

**Second. A separate track appears: "close the blind spot."** Everything marked T3 is not a refusal but an option: beneficial owners in Austria, members of Romanian companies, first-instance cases, the Spanish central register. Our blind spots become a documented capability, and the network of local operators becomes an asset that can't be copied by reading a report.

**Third. The capability declaration becomes a mandatory report section.** Not an appendix, not fine print — a section the requester sees before the conclusion. This is exactly what turns "we didn't find it" into "no one can see this, and here's what to do."

---

## 9. AN HONEST OBJECTION THAT MUST BE ACCOUNTED FOR

The globality requirement is correct in substance and **conflicts on timing** with the build-out gate: build out heavy coverage only after real use, not ahead of it — and real use is currently zero.

The conflict is resolved by a split: **we build knowledge now; we don't build the platform yet.**

| Building now | Not building until the gate |
|---|---|
| The jurisdiction register and the procedure for resolving an unfamiliar country | The web interface, personal accounts, billing |
| Connectors to the three countries on axis A8 — where we are unique | Connectors to forty countries "just in case" |
| Global axes A7 and A10 — work everywhere, immediately | Automation of manual axes |

This way the requirement is fully met without turning into a year of development before the first real check. Coverage grows from actual runs; the framework that lets it grow exists as of today.

---

## 10. WHAT HAS BEEN VERIFIED IN THIS DOCUMENT

| Claim | Status |
|---|---|
| Slovakia publishes VAT-payer accounts, XML export, updated 07.08.2026 | **ESTABLISHED** |
| Existence of an API for the Slovak list | **NOT CONFIRMED** — not stated on the official page |
| Poland and Czechia publish accounts; thresholds 15,000 zł and 540,000 Kč | **ESTABLISHED** |
| Fully public beneficial-owner registers: EE, LV, NO, PL, GB, CA, NG; KY and TC since 2025 | **ESTABLISHED** |
| Expansion of EU beneficial-owner register access in mid-2026 | **ESTABLISHED** |
| BRIS: 27 EU countries + Iceland, Liechtenstein, Norway, real-time query | **ESTABLISHED** |
| GLEIF: 3.02 million active LEIs as of Q1 2026 | **ESTABLISHED** |
| OpenCorporates: 145–170 jurisdictions | **CLAIMED by the vendor**, figures diverge within its own materials |
| Availability levels for countries beyond those we verified | **ESTIMATE BY FAMILY PROFILE** — not verified by hand |
| Existence of other countries publishing taxpayer accounts | **NOT FULLY VERIFIED** — verified: PL, CZ, SK, HU, BG, RO |
