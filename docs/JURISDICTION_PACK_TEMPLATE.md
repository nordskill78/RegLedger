# JURISDICTION PACK — SCHEMA (v1, for counterparty due diligence)
> Pack schema (sections D1–D12) for the counterparty and payment due-diligence task.
>
> **Principle.** The verification method is global; only the data is local. The pack is the only place where country specifics live. The pipeline itself never changes.
>
> **Inheritance.** `Regional pack` (shared: EU — GDPR, VIES, BRIS, EU sanctions) → `Country pack` (deltas only) → `Municipal/sector note` when needed.
>
> **Confidence discipline (non-negotiable).** Every field is tagged `[verified: source + date]`, `[desk: source]`, or `[unverified]`. Legal and tax fields are input for a commercial judgment, NOT legal advice. No field states a legal conclusion.

---

## PACK HEADER
- **Jurisdiction:** <Country> (Region: <EU / EEA / UK / CIS / North America / …>)
- **Filled in:** <date> · **Reviewed by:** <person/panel> · **Status:** SEED / DRAFT / VERIFIED
- **Inherits regional pack:** <file or "none">
- **Last freshness review date:** <date> ⚠️ packs go stale — registries close (precedent: the EU UBO registries closed in 2022–2025). Review is mandatory every 6 months.

---

## C1. Company register → Phases P1, P3-L0/L3
- Register name, URL, holding authority.
- What is publicly free / what is paid / extract price.
- Whether an open API exists (critical for automation).
- National identifier format + checksum rule.
- What exactly the extract proves: existence, status, address, directors, capital, change history.
- `[tag + source]`

## C2. Insolvency and enforcement → P3-L1 [KILL gate]
- Bankruptcy/restructuring register: URL, search by name/ID, access.
- Register of enforcement proceedings / debtors.
- Whether debts to the budget are published.
- `[tag + source]`

## C3. Courts → P3-L6
- Whether rulings are published; which instances are covered; search by party.
- **Are ACTIVE first-instance cases visible** (in most EU countries — no; this is a systemic blind spot and must land in the report).
- `[tag + source]`

## C4. Owners and beneficial owners → P3-L4
- Whether shareholders/members are public; where exactly.
- Status of the UBO register after the CJEU ruling of 22.11.2022 (public access is closed in most EU countries).
- Workarounds: disclosure within the company register itself, financial statements, GLEIF Level 2, requiring the document directly from the counterparty.
- `[tag + source]`

## C5. Financial statements → P3-L5
- Whether the company is required to publish statements; which forms; size threshold.
- Publication lag (usually 8–18 months — must be stated in the report).
- Cost of obtaining; whether an audit opinion exists.
- `[tag + source]`

## C6. Tax status and the **bank account register** → P3-L5 + payment check ⭐
- VAT-payer registration check (in the EU — VIES + national register).
- **⭐ THE PRODUCT'S KEY FIELD: does the state publish taxpayers' official bank accounts?**
  - If YES (e.g. Poland, Czechia) — register URL, account format, whether an API exists, and **what the legal/tax consequences are of paying into an unpublished account**.
  - If NO — state explicitly: "reconciling the account against a state register is impossible in this jurisdiction" → recorded in the run file as a T4 axis, as an unverifiable dependency + a compensating procedure (call the number from the register, not from the letter).
- Public lists of tax debtors.
- `[tag + source]`

## C7. Licenses and sector registers → P3-L3
- Registers of regulated activities (finance, insurance, transport, pharma, construction, food).
- For financial counterparties — the regulator's register (in the EEA: national register + EBA/ESMA registers).
- `[tag + source]`

## C8. Public procurement and blacklisted suppliers → P3-L7
- Contract register (in the EU — TED + national portal).
- Register of blacklisted/excluded suppliers — a free performance track record.
- `[tag + source]`

## C9. Sanctions and local lists → P3-L2 [KILL gate]
- National lists on top of the consolidated EU / OFAC / UK OFSI / UN list.
- Local restrictive measures, registers of extremist organizations, etc.
- `[tag + source]`

## C10. Local fraud patterns → P5 (rules engine)
- Typical local schemes: shell companies, phoenix companies, nominee directors, mass-registration addresses.
- Local thresholds for rules: "director of more than N companies," "address with more than M companies," "company age < K months."
- Known mass-registration addresses and service providers.
- `[tag + source]`

## C11. Legal data regime → cross-cutting
- GDPR/equivalent: legal basis for processing directors' and beneficial owners' data, retention period, right to object.
- Registry ToS restrictions: whether automated collection is permitted; where manual access is mandatory (`retrieval_method: human_manual`).
- `[tag + source]`

## C12. Identifiers, language, and search → P1, P3-L6/L7
- Formats of all IDs (registration number, tax number, statistical number) + checksum algorithms.
- **Search queries in the local language** (courts and news are not searched in English).
- Company-name transliteration variants; legal forms and their abbreviations; false friends of translation.
- `[tag + source]`

---

### KILL shortlist (derived from the pack)
3–5 jurisdiction-specific conditions that most often mean "do not work with this counterparty." Used in the fast check (P3-L0…L2) before everything else.

### HONESTY MATRIX (mandatory to fill in)
A table of "pipeline layer → availability in this jurisdiction": ✅ free remote · 💰 paid · 🟡 only with the counterparty's consent · 🔴 structurally blocked.
This matrix is mechanically turned into the **"Unverified critical dependencies"** report section. A pack without a filled-in matrix is considered incomplete and is not admitted to production.

---

## ⛔⛔ MANDATORY FOR ANY NEW JURISDICTION

A pack describes **how to read and record** — sources, access, cost, controls, and what an
empty result does not mean. It never contains report wording, risk weights or verdicts: those
are out of scope for this repository (see `SCOPE.md`), and a pack that tries to carry them is
rejected in review. The pack is admitted only after `python tools/playbook.py --check` passes
and every `search` / `query` / `lookup` step carries a control subject or an honest
`control_plan`.
