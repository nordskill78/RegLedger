<!-- generated from data/playbooks/NL.json — DO NOT EDIT BY HAND -->
# VERIFICATION ROUTE — Netherlands (NL)
> This file is **generated** from `data/playbooks/NL.json`. Make edits in the pack,
> then run `python tools/playbook.py --build-md`. Manual edits here are wiped out.

**Pack verified:** 2026-08-19

A jurisdiction with a rare combination: companies' annual accounts are public, while ownership is closed by law — the EU beneficial-owner register is inaccessible to anyone. Three fields that the Chinese registry gives away for free — capital, the director, headcount — are sold here, and cheaply. Live case run through in full.

## Identity cross-check — before querying sources

- The identity key is the eight-digit trade register number. ⛔ SEARCHING BY IT RETURNS A FALSE ZERO: verified 19.08.2026 on both tabs against a control of 211 records for a third-party name. Search by name, cross-check the number in the found entity's record.
- The search is not diacritic-sensitive: a query without a circumflex returns an entity recorded with a circumflex. Take the spelling from the statutory-name field in the record, not from what was typed.
- The twelve-digit establishment number and the eight-digit registry number are different things. One entity can have several establishments and just as many establishment numbers.
- The RSIN fiscal number is not shown in the free tier: it appears in the registry history and in the certified extract. The VAT number is built as NL + RSIN + B + sequence number.
- Entities that have ceased activity and trade names that have lapsed are hidden by search filters by default. Clear the filters before drawing a conclusion, not after.

---

## Route

### Step `nl-hr-search` — Netherlands Trade Register search (Chamber of Commerce), open part

| | |
|---|---|
| axis | `a1_identity` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | existence and registration status · statutory and trade name · registry number and establishment number · legal form · address · full description of the object of activity via the disclosure button |
| **control** | Heineken — must return over two hundred records; on 19.08.2026 it returned 211 |
| ⛔ an empty result does NOT mean | An empty result by NUMBER means nothing: search by number is broken. An empty result by name with filters cleared means the entity is absent both among active and among ceased entities. |

⚠️ **Trap.** ⛔ SEARCH BY REGISTRY NUMBER RETURNS ZERO on an existing entity — on both the general tab and the registry tab. The same entity is found by name. Verified 19.08.2026.
⚠️ **Trap.** ⛔ SEARCH BY ADDRESS DOES NOT WORK, although the field's placeholder promises it. A query by an address where the entity in question is certainly located returns zero. The "who else sits at this address" axis is not closed in the free tier.
⚠️ **Trap.** The activity description in the results is truncated with an ellipsis. The full wording is disclosed by the show button and differs from what the client calls it.

### Step `nl-hr-catalog` — Registry document catalogue for a specific entity

| | |
|---|---|
| axis | `a3_financials` |
| actor | run by a human — captcha, login, or rendering |
| access | no login · open from the EU |
| cost | 0 |
| yields | list of years for which accounts were filed, and the type of each filing · date the incorporation deed was filed · presence or absence of articles amendments and merger deeds · a direct notation of the absence of group ties · prices of every paid product for this entity |
| **control** | ⭐ On 18.08.2026 the catalogue for a live entity (the Chamber of Commerce number of the live entity is withheld in the public edition) returned a NON-EMPTY list: annual accounts for seven years — 2019–2025 — with each filing classified, registry history from 23 May 2010, an overview of filed documents and the filed notarial deeds themselves. ⭐⭐ THE MOST VALUABLE KIND OF CONTROL: on group ties the catalogue did not stay silent but printed a DIRECT NOTE "not available for this company — no group ties." A source that can say "no" in words makes a negative conclusion drawn from it safe. Repeat measurement on 21.08.2026: direct requests to catalogue addresses return 404, the registry's machine interface returns 401 without a key. |
| ⛔ an empty result does NOT mean | Absence of an item in the catalogue means the document was not filed for that entity. |

⚠️ **Trap.** ⭐ A FREE AXIS THAT CHINA DOES NOT HAVE: the list of filed accounts is visible before payment. The mark "provisional" means the members' meeting has not adopted the accounts.
⚠️ **Trap.** The list of filed notarial deeds reveals whether the articles have changed: one "incorporation deed" entry and no "amendment of articles" entry means the articles have not changed since incorporation.
⚠️ **Trap.** Group ties are marked directly: "not available for this company — no group ties." This is a registry record, not an empty field.
⚠️ **Trap.** ⚠️ CORRECTED 21.08.2026: THE STEP IS NOT MACHINE-READABLE, IT IS OPERATOR-RUN. Measurement: the catalogue lives inside a browser-side application — direct requests to plausible addresses return 404, the registry's machine interface requires a key (401). Plan the step through the browser; record a 404 from guessing the address as a guessing failure, NOT as the source going silent.

### Step `nl-hr-history` — Trade register history from 23 May 2010

| | |
|---|---|
| axis | `a2_status` |
| actor | run by a human — captcha, login, or rendering |
| access | free registration · open from the EU |
| cost | 2,95 € |
| yields | RSIN fiscal number · former statutory and trade names · former addresses with start and end dates · former descriptions of activity · officers who have left office |
| **control** | for the entity under review, the address column must contain at least the current address; emptiness in ALL columns for an otherwise non-empty record is a sign of a fault, not of unchangedness |
| ⛔ an empty result does NOT mean | An empty column means the absence of CHANGES in that column, not the absence of a value. An empty column of departed officers means no one has left the governing body. |

⚠️ **Trap.** ⭐ Gives the RSIN, which is not in the free tier, and thereby opens VAT-number verification.
⚠️ **Trap.** Address changes are recorded at the ESTABLISHMENT, while the legal entity itself may have an empty address history. Read both columns.

### Step `nl-hr-extract` — Trade register extract, digitally certified

| | |
|---|---|
| axis | `a4_management` |
| actor | run by a human — captcha, login, or rendering |
| access | free registration · open from the EU |
| cost | 9,60 € certified by e-mail; 2,95 € on-screen view without certification; 19,20 € certified on paper by post |
| yields | officers by name, their powers and dates of taking office · the sole shareholder, if recorded · AUTHORISED AND PAID-UP CAPITAL · headcount · date of first registration and date of the incorporation deed · wording on whether the latest accounts have been adopted · activity codes |
| **control** | certification is verified programmatically from the file: signature range, ETSI.CAdES.detached form, QcCompliance and QcType statements with the value "seal" in the certificate |
| ⛔ an empty result does NOT mean | Absence of the officers field means the registry does not publish it for this legal form, not the absence of a governing body. |

⚠️ **Trap.** ⭐ THIS IS WHERE ALL THE SHORTFALL SITS: capital, officers and headcount are absent as a class in the free tier.
⚠️ **Trap.** ⛔ THE DIGITAL SEAL DIES ON PRINTING. The registry states directly: the document retains validity only while transmitted digitally. A client who needs paper should order the paper version for 19,20 €, not print the digital one. The opposite of Liechtenstein, where a printout carries a presumption of authenticity.
⚠️ **Trap.** The extract states its own certification in printed text on every page and names where to verify it. No explanation to the client is required.
⚠️ **Trap.** The English edition is selected at order time at no extra cost.

### Step `nl-hr-deed` — Incorporation deed and other filed notarial deeds

| | |
|---|---|
| axis | `a7_ownership` |
| actor | run by a human — captcha, login, or rendering |
| access | free registration · open from the EU |
| cost | from 3,90 € uncertified; 9,60 € certified |
| yields | FOUNDERS BY NAME · number, numbering and nominal value of each founder's shares · first directors · the notary, their office and official number · end date of the first financial year · full text of the articles with the object of activity |
| **control** | the processing page at the end of the deed must contain the registry's acceptance report: date, time, the notary's name and the result of verifying their signature |
| ⛔ an empty result does NOT mean | Absence of a deed in the catalogue means the company was incorporated before deeds were digitised, not the absence of founders. |

⚠️ **Trap.** ⭐ THE ONLY LAWFUL ROUTE TO THE OWNER when the Union's beneficial-owner register is closed.
⚠️ **Trap.** ⛔ PART OF THE INFORMATION IS REDACTED BY THE REGISTRY ITSELF: redaction bars sit over the scan. Places of birth, document numbers and home addresses are covered. A purchased deed is a redacted copy, not the full text.
⚠️ **Trap.** ⛔ THE OWNERSHIP STRUCTURE IN THE DEED IS AS OF THE DAY OF INCORPORATION. Share transfers are notarial but are not entered in the trade register and are publicly invisible. An unchanged charter and an unchanged governing body are circumstantial arguments, not proof.
⚠️ **Trap.** The deed is notarial and always in Dutch: there is no English edition of deeds.
⚠️ **Trap.** The presence of a sworn translator in the deed means the founder did not know the language, and names whose address the translator used.

### Step `nl-hr-accounts` — Annual accounts for a specific financial year

| | |
|---|---|
| axis | `a3_financials` |
| actor | run by a human — captcha, login, or rendering |
| access | free registration · open from the EU |
| cost | from 3,90 € per year |
| yields | balance sheet total · equity · fixed and current assets · liabilities · in some cases average headcount |
| **control** | the list of years in the free catalogue and the years offered for purchase must match: a discrepancy means a catalogue fault, not the absence of accounts |
| ⛔ an empty result does NOT mean | Absence of a year in the list means no accounts were filed for that year. |

⚠️ **Trap.** Small and micro companies file an abridged balance sheet WITHOUT a profit-and-loss account: there will be no revenue or profit in it. This is a property of the size regime, the same for every company of that size.
⚠️ **Trap.** Authorised capital is taken from the extract, not from here: accounts are needed for the balance sheet and equity.

### Step `nl-hr-filings` — Overview of filed documents

| | |
|---|---|
| axis | `a8_group` |
| actor | run by a human — captcha, login, or rendering |
| access | free registration · open from the EU |
| cost | 2,95 € |
| yields | merger proposals · LIABILITY STATEMENTS of a parent company |
| **control** | the overview must contain no fewer entries than are visible in the free catalogue of filed documents for the same entity |
| ⛔ an empty result does NOT mean | Absence of a liability statement does not mean the absence of a parent company. |

⚠️ **Trap.** ⭐ A liability statement reveals a parent company even when the group tie is not recorded in the registry.

### Step `nl-insolvency` — Central Insolvency Register of the Dutch Judiciary

| | |
|---|---|
| axis | `a5_insolvency` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | bankruptcy, suspension of payment, debt restructuring · the date as of which the information is updated |
| **control** | ⛔ CONTROL ON THIS SOURCE DID NOT PASS: common words in company names returned zero. A negative conclusion is not published on this source alone — the axis is closed by the official gazette repository |
| ⛔ an empty result does NOT mean | Zero means the absence of an OPEN procedure and of a record within the retention period. The register keeps a record for six months after the closure notice is published and has been maintained since 1 January 2005. |

⚠️ **Trap.** Retention is limited: history beyond the period is closed off by the official gazette repository, which has no limit.

### Step `nl-officiele-bekendmakingen` — Single repository of official publications of the Kingdom of the Netherlands

| | |
|---|---|
| axis | `a5_insolvency` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | bankruptcy and liquidation notices · supervisory authority decisions · administrative acts against the entity · merger publications |
| **control** | the word "bankruptcy" — over twenty-eight thousand records; the entity's city of registration — over seventeen thousand |
| ⛔ an empty result does NOT mean | Zero with the control passed means no mentions for the entire period the repository has been kept. |

⚠️ **Trap.** Check both spellings of the name if it contains diacritics.

### Step `nl-courts` — Official database of published Dutch court decisions

| | |
|---|---|
| axis | `a6_litigation` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | published court decisions of all instances by full-text query |
| **control** | a distinctive word from the name — must return a non-empty result; on the verified case it returned 119 decisions |
| ⛔ an empty result does NOT mean | ⛔ NOT EVERYTHING is published: the database itself states that only part of the decisions are published, by selection criteria. Zero means absence from the PUBLISHED corpus, not absence of disputes. |

⚠️ **Trap.** The search box in the results side panel does not work: search again from the start page.
⚠️ **Trap.** Take an exact phrase in quotation marks, otherwise the search splits it into words.

### Step `nl-bag` — Basic Register of Addresses and Buildings (Cadastre)

| | |
|---|---|
| axis | `a10_reality` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | BUILDING PURPOSE — residential or non-residential · year built · floor area · object status · building and object identifiers · municipality |
| **control** | for any known address an object with an identifier must be returned; the identifier is cross-checked against the energy-label register |
| ⛔ an empty result does NOT mean | Absence of an object means an error in how the address was written, not the absence of a building. |

⚠️ **Trap.** ⭐ A DIRECT ANALOGUE OF THE CHINESE "PRODUCTION REALITY" AXIS: shows whether the address holds an office or a residential building.
⚠️ **Trap.** Input format: "Street N, POSTCODE". The format "POSTCODE N" leads to a different city.
⚠️ **Trap.** ⛔ The record header updates with a delay: after changing the query it may still show the PREVIOUS object while the fields are already new. Open the record by identifier again.

### Step `nl-energielabel` — State register of building energy labels

| | |
|---|---|
| axis | `a10_reality` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | label class · survey date and registration date · heated-zone floor area · certificate holder · building identifiers — cross-checked against the basic address register |
| **control** | the building identifiers must match those returned by the basic address register |
| ⛔ an empty result does NOT mean | Absence of a label means the object has not been sold, let, or put into operation since 2008. |

⚠️ **Trap.** ⭐ The label is mandatory on sale, letting, and putting an object into operation: its date is an independent time anchor for a transaction involving the premises.
⚠️ **Trap.** Gives a second, independent confirmation of the building's purpose and floor area.

### Step `nl-vies` — European Commission VAT Information Exchange System (VIES)

| | |
|---|---|
| axis | `a9_licence` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | validity of the number for intra-Union transactions |
| **control** | the system's own status page must show the member state green at the time of the query; otherwise the answer means nothing |
| ⛔ an empty result does NOT mean | "Invalid" means the absence of registration FOR CROSS-BORDER transactions within the Union, not the absence of a tax registration altogether. |

⚠️ **Trap.** Requires the RSIN, which appears only in the registry history or in the certified extract.
⚠️ **Trap.** The number is built as NL + RSIN + B + sequence number. Check at least the first two sequence numbers.

### Step `nl-afm-dnb` — Licence register of the financial markets supervisor (AFM) and the public register of the central bank (DNB)

| | |
|---|---|
| axis | `a9_licence` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | licences of financial intermediaries and advisers · status of a bank, payment and e-money institution, exchange office, insurer, pension fund · TRUST OFFICE STATUS |
| **control** | a common word in company names — must return a non-empty result; on 19.08.2026 it returned 1,870 and 9 records respectively |
| ⛔ an empty result does NOT mean | Zero means the absence of a licence, not the absence of activity. |

⚠️ **Trap.** ⭐ A company providing registered-office, directorship or administration services is required to hold a trust-office licence. Its absence given such an object of activity is an independent circumstance.
⚠️ **Trap.** The licence register is exported in full as XML and CSV — suitable for local verification, like sanctions lists.

### Step `nl-tenders` — Dutch public procurement platform and the Supplement to the Official Journal of the European Union

| | |
|---|---|
| axis | `a11_procurement` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | notices and award announcements of contracts with public buyers |
| **control** | a distinctive word from the name — must return a non-empty result on both platforms; on 19.08.2026 it returned 14 and about 5,900 |
| ⛔ an empty result does NOT mean | Zero means the absence of contracts with public buyers covered by the platform. |

⚠️ **Trap.** ⛔ THE NATIONAL PLATFORM HAS A "LAST THIRTY DAYS" FILTER ON BY DEFAULT. Clear it BEFORE the query, otherwise zero means only the window.
⚠️ **Trap.** Take an exact phrase in quotation marks.

### Step `nl-webarchive` — Domain name system and the internet archive

| | |
|---|---|
| axis | `a12_web` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | existence of an active domain in the main zones · EXISTENCE OF ARCHIVED SNAPSHOTS OF PAGES OVER ALL TIME |
| **control** | a neighbouring domain name of the same root must have both a record and archived snapshots |
| ⛔ an empty result does NOT mean | Absence of archived snapshots means a site under this name never existed at any point, not that it is closed today. |

⚠️ **Trap.** The archive answers more strongly than checking an active record: it distinguishes "not now" from "never was".

### Step `nl-kadaster` — Title extract for the object (Cadastre)

| | |
|---|---|
| axis | `a13_property` |
| actor | run by a human — captcha, login, or rendering |
| access | free registration · open from the EU |
| cost | about 3,10 € |
| yields | owner of the object at the company's address — a natural or legal person |
| **control** | for an address with a known existing building the extract must return an object; the cadastral identifier is cross-checked against the basic register of addresses and buildings |
| ⛔ an empty result does NOT mean | Not ordered. |

⚠️ **Trap.** Personal data of a natural person: kept only in the order file, not carried into memory.

## Authenticity verification and cross-checks

- A certified extract states its own certification in printed text on every page and names the method of verification. Verification is done by a viewer application that reads the electronic seal.
- The qualified nature of the seal is verified from the file: signature range, ETSI.CAdES.detached form, a separate ETSI.RFC3161 timestamp, a validation-data store, and in the certificate the QcCompliance, QcSSCD and QcType statements with the value "seal".

## Seasonal windows — miss it, wait for the next one

- The supervisor's licence register prints the date of its own update on the results page — quote it together with the result.
- The central bank's public register updates every business day at six in the morning.
- The Central Insolvency Register prints the date as of which the information is current.

## Mirrors — where this country shows up in someone else's data

- Commercial credit reports give payment behaviour, a credit limit and an officer's network — which other legal entities they hold office in. Price range 30–75 €. A direct analogue of the affiliated-persons list in the China route.
- The single search across the Union's registers is closed by an anti-spam slider and a mandatory consent checkbox: an operator step, and it gives nothing beyond the record card.

## Deriving numbers from statutes

- A matching start date between the first address and the incorporation deed means the company has not moved between birth and the first recorded change.
- An empty column of departed officers alongside a non-empty governing body means the current composition is the same as at incorporation.
- One entry in the list of notarial deeds means the name, seat, object of activity and share capital have not changed since incorporation: all four run through the articles.
- Absence of accounts for the incorporation year is explained by an extended first financial year — its end date is recorded in the incorporation deed and is verified against it, not assumed.
- A company address matching the founder's address in municipal records means registration at the member's place of residence.

## Documents the counterparty supplies itself

- A certified extract — 9,60 €, ordered by us directly, without an intermediary and without local ID verification. A counterparty's refusal to provide a document of this price is itself a circumstance.
- The full package from the registry for one entity: extract 9,60 plus accounts from 3,90 per year plus incorporation deed 9,60 plus history 2,95 plus overview of filed documents 2,95.

## Not obtainable by anyone

- ⛔ ⛔ Beneficial owners — public access to the EU beneficial-owner register is closed by a ruling of the Court of Justice of the European Union. Not opened for any money for any Union company.
- ⛔ ⛔ Share transfers after incorporation — notarial but not entered in the trade register, publicly invisible.
- ⛔ ⛔ Asset seizures — the register is not public.
- ⛔ ⛔ Tax arrears — not published by name.
- ⛔ ⛔ Neighbours at the same address — the trade register's address search is broken, the axis is not closed in the free tier.
- ⛔ ⛔ Revenue and profit of a small company — the abridged balance sheet does not contain them.
