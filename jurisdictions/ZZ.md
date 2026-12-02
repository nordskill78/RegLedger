<!-- generated from data/playbooks/ZZ.json — DO NOT EDIT BY HAND -->
# VERIFICATION ROUTE — GLOBAL LAYER — works in any jurisdiction (ZZ)
> This file is **generated** from `data/playbooks/ZZ.json`. Make edits in the pack,
> then run `python tools/playbook.py --build-md`. Manual edits here are wiped out.

**Pack verified:** 2026-08-21

⭐⭐⭐ THE ANSWER TO THE TASK "RAISE THE REPORT BAR TO 18,000 CHARACTERS IN ANY COUNTRY". The bar is met not by padding and not by country-specific depth, but by this layer: fifteen axes, EACH OF WHICH DOES NOT DEPEND ON SOURCES OF THE COUNTERPARTY'S COUNTRY and therefore works the same for Poland and for the Seychelles alike. All measured live on 20.08.2026 from the EU, all free. Running this layer is mandatory for EVERY case, regardless of jurisdiction, BEFORE turning to national sources: it sets the floor for the report's content. Its special value is in closed jurisdictions: where the national registry stays silent about ownership, the global layer gives up the parent, subsidiaries and offshore ties. ⭐ 20.08.2026 THE PRIOR _GLOBAL PACK FROM 10.08.2026 WAS MERGED INTO THIS PACK: seven axes not previously here — examination of the submitted files themselves, antitrust authority decisions, the subsidiary list in a listed parent company's annual report, THIRD-country customs data, procurement award announcements in any country, checking an address for a serviced office, and mandatory-membership registers. Step identifiers were preserved. There is now ONE global pack.

## Identity cross-check — before querying sources

- ⭐ MAIN POINT: THE GLOBAL LAYER RUNS FIRST, NOT LAST. It is cheap, machine-readable, and often gives the entity's official nomenclature, its address and its group before the national registry even opens. In closed jurisdictions it is the only source of content.
- There are four keys for the global layer, and they differ: the full name with a run through legal-form suffixes, the Legal Entity Identifier (LEI), the domain name, and the natural person's name. Each opens its own set of axes.
- ⚠️ Running through the suffixes is mandatory: Limited, Ltd., Ltd, Corp., Corporation, Co., Inc., N.V., B.V., GmbH, S.A. The same entity carries different suffixes in different sources, and a search on one gives a false zero on another.
- ⛔ A NAME MATCH IN A GLOBAL SOURCE IS NOT IDENTIFICATION. All these databases are worldwide, and namesakes in them are the norm. A match is confirmed by a second marker: address, national registry number, country, date.
- The Legal Entity Identifier carries within it a reference to the national registry and the entity's number in it: this is a ready-made bridge between the global and the national layer.
- ⛔⛔ CITE A LEGAL PROVISION ONLY IN ITS CURRENT VERSION. The procedure worked out 24.08.2026 on an Andorran case, where I quoted the original text of a law that had since been rewritten by three amending acts: (1) find the amending acts; (2) ⚠️ TAKE THE LIST OF AMENDING ACTS FROM THE MOST RECENT ONE OF THEM, not from a title search — on the live case the title search found two acts, while the text of the latest one lists three: the third had a different title and was not found by title; (3) pull the latest act and count in it the mentions of the needed articles together with the phrases "article N is amended" and "is restated as follows"; (4) read the transitional provisions: do they exempt previously established entities from the amended articles; (5) read the entry-into-force provision. ⇒ Renumbered subsections of an article are a separate trap: on the live case subsection 2 became subsection 3.

---

## Route

### Step `zz-lei-record` — ⭐⭐ Worldwide Legal Entity Identifier (LEI) system — a machine interface without a key

| | |
|---|---|
| axis | `a1_identity` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | the OFFICIAL LEGAL NAME as spelled in the national registry · the LEGAL ADDRESS AND HEADQUARTERS ADDRESS as separate fields with country and city · the entity's STATUS — active or terminated · the legal form as a code from the international directory · ⭐ THE NAME OF THE NATIONAL REGISTRY AND THE ENTITY'S NUMBER IN IT — a ready-made bridge into the national layer · the entity's traded securities codes |
| **control** | 20.08.2026 a query by the name of a large Dutch company returned the code, the legal address with street and city, status ACTIVE, the legal-form code, the national registry identifier and the entity's number in it. A search by a control substring returned five entities from five different countries. ⭐ 20.08.2026 coverage of the Kingdom of Saudi Arabia was measured: 5,960 entities with an LEI. The national registry number filter was checked on a live record and returned one entity. |
| ⛔ an empty result does NOT mean | Absence of the entity means it never obtained an LEI. The code is obtained mainly by financial-market participants and parties to securities transactions; the absence of a code for an ordinary trading company is normal and is NOT a negative indicator. |

⚠️ **Trap.** ⭐⭐ THE MOST UNDERRATED AXIS IN THE WHOLE DIRECTION. Gives the official name and address WITHOUT A SINGLE QUERY TO THE COUNTERPARTY'S COUNTRY.
⚠️ **Trap.** The search works by exact name and by substring: running through suffixes is mandatory.
⚠️ **Trap.** The legal address and the headquarters address routinely diverge and both are genuine — these are two different fields, not an error.
⚠️ **Trap.** ⛔⛔ A POSITIVE CONTROL IS TAKEN FROM A LIVE RECORD, NOT MADE UP. Measurement 20.08.2026: the control for the national-registry-number filter was set on a plausible but invented number — the filter returned zero, and the control LOOKED passed while checking nothing. The correct control: take the number from a certainly existing entity's record and find that entity with the same filter. A general rule for every axis: the control value must be already known to the source.

### Step `zz-lei-group` — ⭐⭐⭐ Ownership relationships in the same worldwide system: direct parent, ultimate parent, direct and ultimate subsidiaries

| | |
|---|---|
| axis | `a8_group` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | the entity's DIRECT PARENT with its code, name and country · the ULTIMATE PARENT — the top of the group · the LIST OF SUBSIDIARIES with names and countries · the group structure crossing jurisdictional borders |
| **control** | 20.08.2026 a query for the list of direct subsidiaries of a Dutch entity returned seven companies, among them one registered IN VIETNAM. The layer crosses jurisdictions and is visible from places where the national registry is closed. |
| ⛔ an empty result does NOT mean | A "no record" answer about a parent means one of two things: the entity has no parent, OR the entity has declared an absence of the disclosure obligation. Distinguish by the response code, not by the emptiness. |

⚠️ **Trap.** ⭐⭐⭐ THIS IS THE OWNERSHIP AXIS OPEN WHERE THE NATIONAL REGISTRY CLOSES IT. For the Netherlands, Liechtenstein, China and the Seychelles ownership is priced at T4 — while here the parent and subsidiaries are given up free and by machine.
⚠️ **Trap.** ⚠️ COVERAGE IS INCOMPLETE: relationships are disclosed by entities obliged to do so. Absence of a record does NOT mean the absence of a group.
⚠️ **Trap.** Subsidiaries are returned page by page: read all pages, not just the first.

### Step `zz-icij-offshore` — ⭐⭐ Worldwide database of offshore entities, their officers, intermediaries and addresses, published by an international consortium of investigative journalists. Full local copy: data/offshore/, file-based search — python tools/offshore.py

| | |
|---|---|
| axis | `a3_owners` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | the offshore entity, its JURISDICTION OF INCORPORATION and connected country · ⭐ OFFICERS — that is, the names behind the entity · the INTERMEDIARY that incorporated the entity · the ADDRESS and everyone who uses it · the source of the information — the specific investigation |
| **control** | 20.08.2026 a one-word query on the front end returned twelve offshore entities from six jurisdictions with the source named for each. The same day the whole dataset was downloaded (snapshot 29.07.2026): the local copy holds 814,344 entities, 771,315 officers, 26,768 intermediaries, 3,339,267 connections; the tools/offshore.py --selftest self-check confirms population for all four closed jurisdictions, and a live BVI node's record card returned shareholders and directors with dates, the intermediary, and the address. |
| ⛔ an empty result does NOT mean | Absence of an entity means it never made it into the published dataset. The database covers leaks up to 2020 and is not a registry: emptiness does NOT mean the absence of offshore ties. |

⚠️ **Trap.** ⭐⭐ THE ONLY OPEN SOURCE NAMING THE PEOPLE BEHIND OFFSHORE ENTITIES. For the Seychelles, the British Virgin Islands, Belize and Panama, where ownership is closed by law, this is the only ownership axis at all.
⚠️ **Trap.** ⚠️ THIS IS NOT A REGISTRY, IT IS A LEAK PUBLICATION. The data cuts off at 2020 and may be stale. It goes into the report with the source and year named, and only as a publication, not as an authority's record.
⚠️ **Trap.** ⚠️ THE SOURCE'S OWN DISCLAIMER: inclusion of a person in the database does not mean and does not imply wrongdoing; people and entities can share the same name. Confirm identification with an address or another marker.
⚠️ **Trap.** ⚠️ JURISDICTION CODES IN THE DATASET ARE INCONSISTENT: one jurisdiction lives under several codes (BVI — BVI/VGB/VG, Panama — PMA/PAN/PA, Seychelles — SEY/SYC). Filtering by one code silently loses records; filter by the jurisdiction's text description or by all codes at once.
⚠️ **Trap.** The main channel is the local copy data/offshore/ (snapshot 29.07.2026, provenance and checksums in data/offshore/SOURCE.md): the result is reproducible from the file, like with sanctions lists. The front end responds with a bot-defence challenge — it is a backup channel for cross-checking, through the browser.

### Step `zz-sanctions-local` — ⭐ Full local copies of sanctions lists and file-based screening

| | |
|---|---|
| axis | `a7_sanctions` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | matches for the entity, for each named natural person and for each number · a reproducible result: the check repeats against the same file |
| **control** | each file must contain names known to be included as controls; checked 20.08.2026 on five files — the control found matches in all of them; on 20.08.2026 the lists were re-pulled, and the control designation known to be listed was found in each of the five files. |
| ⛔ an empty result does NOT mean | Absence of matches means absence from the CHECKED lists as of the download date, not the absence of restrictions altogether. |

⚠️ **Trap.** ⚠️ A PARTIAL MATCH ON A COMMON WORD IS EXAMINED LINE BY LINE, NOT COUNTED. Checked on an Arabic name: nine matches turned out to be one record about a different person.
⚠️ **Trap.** ⛔ The screening detail is not carried into the client edition: the client is told the outcome, not someone else's record.
⚠️ **Trap.** Run former names of the entity too — otherwise a false zero.
⚠️ **Trap.** ⚠️ THE REPORT STATES THE LIST'S ISSUE DATE, NOT OUR DOWNLOAD DATE. Measurement 20.08.2026: the report claimed "based on full downloads as of 20 August", while the copies were obtained on 18 August, and the European Union list was issued by the authority on 5 August. The claim ran ahead of the fact. The issue date sits in the first field of the list file itself — read it, do not substitute the date of the work.

### Step `zz-edgar-fts` — ⭐ Full-text search of issuer filings submitted to the US Securities and Exchange Commission (SEC EDGAR)

| | |
|---|---|
| axis | `a8_group` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | MENTIONS OF THE ENTITY IN THE FILINGS OF ANY US ISSUER · the filer, the document type and the date for each mention · ⭐ subsidiary lists, contracts and exhibits where the entity is named as a party · proof of belonging to a listed company's group |
| **control** | 20.08.2026 a query by the name of a large company in annual reports returned 81 mentions with the filer, document type and date, including contract exhibits from 2003 and 2010. |
| ⛔ an empty result does NOT mean | Absence of mentions means the entity is not named in US issuers' filings, not that it does not exist. |

⚠️ **Trap.** ⭐ CLOSES THE GROUP AXIS WHERE THE NATIONAL REGISTRY STAYS SILENT: a US issuer's subsidiary list proves group membership and exposes neighbouring entities.
⚠️ **Trap.** Search the name in quotation marks, otherwise the results scatter into separate words.
⚠️ **Trap.** Archive depth — from 2001.

### Step `zz-us-courts` — ⭐ Free archive of federal and state court records in the US

| | |
|---|---|
| axis | `a6_litigation` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | US court cases involving the entity · the case name, filing date and court · bankruptcy cases as a separate proceeding type |
| **control** | 20.08.2026 the machine interface returned 585 records with the case name, date and court, including bankruptcy proceedings. |
| ⛔ an empty result does NOT mean | Absence of cases means the absence of US court records under this spelling, not the absence of disputes altogether. |

⚠️ **Trap.** ⚠️ Namesakes: the archive is accessible worldwide and contains natural persons. Identify by the party to the case and by the district, not by name.
⚠️ **Trap.** The axis is especially valuable for Asian and offshore entities: their disputes with American buyers are visible here and not at home.

### Step `zz-uk-register` — ⭐ UK Companies House register — company and OFFICER search without a key

| | |
|---|---|
| axis | `a8_group` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | British companies with similar activity and their status, including a dissolution mark · ⭐ THE LIST OF A NATURAL PERSON'S APPOINTMENTS — every British company where they are listed as director · incorporation dates and addresses · ⭐ the British register also publishes ULTIMATE BENEFICIAL OWNERS |
| **control** | 20.08.2026 a company search returned a machine-readable answer with fields for incorporation date, company type and dissolution flag — without a key and without login. 20.08.2026 repeat measurement: the machine interface returns 401 without a key, the open search page returns a list of companies with numbers. |
| ⛔ an empty result does NOT mean | Absence means the absence of a British link, not the absence of the entity. |

⚠️ **Trap.** ⭐ CHECK EVERY NAMED NATURAL PERSON WITHOUT FAIL: a huge share of international structures have a British link, and beneficial owners are public there.
⚠️ **Trap.** Company search gives a machine-readable answer, officer search gives a page: the second step is operator-run.
⚠️ **Trap.** ⚠️ "WITHOUT A KEY" APPLIES TO THE SEARCH PAGE, NOT TO THE MACHINE INTERFACE. Measurement 20.08.2026: the registry's machine interface answers 401 "Empty Authorization header" — a key is mandatory; meanwhile the open search page returns a list of companies with numbers without login. Plan the step as page parsing, not as a request to the interface, otherwise the 401 will be wrongly recorded as the source going silent.

### Step `zz-trademarks` — ⭐ Worldwide trademark databases — the EU Intellectual Property Office and the World Intellectual Property Organization

| | |
|---|---|
| axis | `a12_ip` |
| actor | run by a human — captcha, login, or rendering |
| access | no login · open from the EU |
| cost | 0 |
| yields | ⭐ THE ENTITY'S ADDRESS AND OFFICIAL NOMENCLATURE FROM THE TRADEMARK FILE — where the country's registry is closed · the entity's patent/trademark attorney · the list of jurisdictions where the entity secured protection — an indicator of foreign-trade maturity · the status of each case |
| **control** | the database must return a non-empty list for any known large rights holder; checked for one mark on Vietnam's national database — 95 cases for the control entity |
| ⛔ an empty result does NOT mean | Absence of cases means the entity never secured protection under this spelling, not the absence of activity. |

⚠️ **Trap.** ⭐ THE MAIN USE: the address and legal form of an entity from a closed jurisdiction are taken from the trademark file at an open office. Checked on the China route.
⚠️ **Trap.** The address in the file is the address as of the filing date, not the current one. Verify separately.
⚠️ **Trap.** The front ends respond to a special-format request or render the results by script: an operator step.

### Step `zz-customs-manifests` — ⭐ US Customs maritime bill-of-lading manifests

| | |
|---|---|
| axis | `a14_trade` |
| actor | run by a human — captcha, login, or rendering |
| access | no login · open from the EU |
| cost | 0 |
| yields | THE FACT OF ACTUAL SHIPMENTS, their volume and cargo description · the SHIPPER'S ADDRESS and buyers' names · the entity's second, export-facing name · substitution of the country of shipment |
| **control** | for a company known to export to the US, the manifests must return at least one shipment; checked earlier on a Chinese supplier — four maritime shipments with an address matching the registry |
| ⛔ an empty result does NOT mean | Absence of shipments means the absence of exports TO THE US, not the absence of foreign trade. |

⚠️ **Trap.** ⭐ THE AXIS DOES NOT DEPEND ON ANY SOURCE FROM THE COUNTERPARTY'S COUNTRY and gives a fact of activity where the registry stays silent.
⚠️ **Trap.** Read the column header, not just the value: the country in the freight-cost column is not the route.
⚠️ **Trap.** The front end renders the results by script: an operator step.

### Step `zz-cert-transparency` — ⭐ Worldwide certificate transparency log for domain security certificates

| | |
|---|---|
| axis | `a13_web` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | ALL SUBDOMAINS of the entity, including internal service names · issue dates — that is, the age of the infrastructure · ⭐ RELATED DOMAINS covered by one certificate · the infrastructure provider |
| **control** | 20.08.2026 a query for a Saudi entity's domain returned 2,140 certificate records in machine-readable form. |
| ⛔ an empty result does NOT mean | Absence of records means the domain had no publicly issued certificates, not that it does not exist. |

⚠️ **Trap.** ⭐ Exposes service subdomains — mail, test, internal — which the entity does not publish.
⚠️ **Trap.** ⛔⛔ A CERTIFICATE COVERING SEVERAL NAMES IS MORE OFTEN SOMEONE ELSE'S THAN SHARED. Measurement 20.08.2026 on a Saudi entity: one certificate carried 37 names, of which ONE belonged to the entity and 36 to unrelated companies from other countries (a shared certificate from a status-page infrastructure provider). Mechanically carrying "related domains" into the report brings in 36 unrelated entities and breaches the sixth prohibition of §0. Before calling a domain related, separate the entity's own names by suffix and explain the rest by a shared provider.
⚠️ **Trap.** ⚠️ THE RESULTS WINDOW DEPENDS ON THE SERVICE: the free tier of one of the services keeps only recent issuances (measurement 20.08.2026 — depth about three months). Infrastructure age CANNOT be calculated from it: the oldest issuance in the results will turn out to be the retention boundary, not the date the entity appeared. Take the age from a log with full history or from the web archive.
⚠️ **Trap.** The service occasionally returns 502 under load: retry, do not record it as silent.
⚠️ **Trap.** ⛔⛔ A COMPOSITE NAME OF THE FORM "name-A.name-B" PROVES ONE HOSTING LOCATION, NOT ONE OWNER. Live case 01.09.2026 (domains not published): within the host-domain's zone there existed names of the form domain-A.domain-host and domain-B.domain-host, and the second one opened a page BYTE FOR BYTE matching domain-B's home page; certificates covered each such name together with the wildcard name of its own domain zone. The conclusion "the sites are under one holder's control" was built on this — and a panel of four external models independently called it a logical leap. Verification showed: they are half right. A name of the form "name-A.name-B" appears in name-B's zone when domain A IS SET UP AT THE SAME HOSTING LOCATION with the operator (hosting-control-panel behaviour), and that is control of a location, not ownership of a domain. ⇒ State "the domains are set up at one hosting location by one administrator", not "belong to one entity".
⚠️ **Trap.** ⭐⭐ WHAT STRENGTHENS A CONCLUSION OF ONE ADMINISTRATOR — NOT THE CERTIFICATE, BUT DELEGATION. One NS query per domain in the circle: matching name servers across all the domains is stronger than any certificate, because zone delegation is changed only by whoever controls the domain at the registrar. Live case: three domains → cdns1/cdns2 of the same operator, one network address. ⛔ A fivefold control is mandatory: (1) a made-up name in the same zone, (2) someone else's known domain in the same zone, (3) the domain of an unrelated business in the same city, (4) the reverse pairing "name-B.name-A", (5) a neighbouring certificate on the same network address. All five must give a refusal or an unrelated set of names; otherwise what you have is a wildcard record or a provider's shared certificate, not a link between entities.

### Step `zz-domain-rdap` — Worldwide domain-name RDAP lookup service

| | |
|---|---|
| axis | `a13_web` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | the domain's registration date — that is, the age of the entity's presence · the registrar and the name servers · the holder, if the national zone discloses it |
| **control** | a query for any existing domain must return a non-empty record with dates |
| ⛔ an empty result does NOT mean | Absence of a record means the zone does not respond on this protocol, not that the domain does not exist. |

⚠️ **Trap.** National zones disclose the holder differently: sometimes by name, sometimes not. Check the zone separately.
⚠️ **Trap.** A domain registered a month before the deal is an independent finding.

### Step `zz-address-reality` — ⭐ Worldwide open-map geocoder — verifying that the stated address exists

| | |
|---|---|
| axis | `a1_identity` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | whether the stated address physically exists · its normalised form with postal code and administrative division · the type of object at the address |
| **control** | 20.08.2026 a query for a Dutch company's address returned a normalised address with house number, block, city, province and postal code. |
| ⛔ an empty result does NOT mean | Not finding an address means it is not described in the open map, not that it does not exist: coverage is incomplete in some countries. |

⚠️ **Trap.** ⭐ The axis applies in ANY country and costs zero. A stated address that does not exist is a strong finding.
⚠️ **Trap.** ⚠️ The answer is returned in the language of the request header: record the language, otherwise the country in the answer will be named unexpectedly.
⚠️ **Trap.** Existence of the address does not mean the entity is located there. This checks the address, not presence.
⚠️ **Trap.** ⛔ EMPTINESS OF AN EXACT SEARCH DOES NOT MEAN THE ADDRESS DOES NOT EXIST. Measurement 20.08.2026 for Riyadh: an exact search gave zero for the street, for the district, and for the district in Arabic spelling, while a fuzzy search on the same map found both the district and four street segments with coordinates. Issue a negative conclusion about an address only after a fuzzy search in the country's language, and set a positive control on an object known to exist in the same city.

### Step `zz-product-registrations` — ⭐ Open data from the US Food and Drug Administration (FDA) — establishment and product registrations

| | |
|---|---|
| axis | `a9_licence` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | the establishment's registration with the US regulator · the list of products cleared for marketing · recalls and warning letters |
| **control** | 20.08.2026 a query for establishment registrations by country code returned 1,723 records in machine-readable form. |
| ⛔ an empty result does NOT mean | Absence of a registration means the entity does not supply regulated products to the US, not that it does not manufacture. |

⚠️ **Trap.** ⭐ Applies to food, cosmetic, pharmaceutical products and medical devices — that is, to a large share of Asian suppliers.
⚠️ **Trap.** Establishment registration is NOT product approval: these are two different records, and they must not be conflated.

### Step `zz-mdb-debarment` — Debarment lists of multilateral development banks and their cross-debarment agreement

| | |
|---|---|
| axis | `a11_procurement` |
| actor | run by a human — captcha, login, or rendering |
| access | no login · open from the EU |
| cost | 0 |
| yields | debarment from procurement recognised by several banks at once · the grounds and the term · affiliated persons of the same debarred entity |
| **control** | the list must be non-empty and contain names with dates |
| ⛔ an empty result does NOT mean | Absence of the entity means absence from the development banks' lists, not the absence of violations. |

⚠️ **Trap.** The lists are rendered by script: an operator step.
⚠️ **Trap.** ⭐ Cross-debarment means that appearing on one list closes procurement at the other banks too — a strong finding about the entity.

### Step `zz-open-web` — Open web search across every spelling of the name and the names of the persons named

| | |
|---|---|
| axis | `a13_web` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | publications about the entity, its brands and its products · former names and alternate spellings · mentions in trade sources |
| **control** | ⭐ A POSITIVE CONTROL FOR TOPIC COVERAGE IS MANDATORY: a search engine that finds neighbouring companies of the same sector and locality but does not find the one under review gives a MEANINGFUL zero. Checked on a Vietnamese case. |
| ⛔ an empty result does NOT mean | Emptiness without a coverage control means nothing: it can be a property of the query, not of the world. |

⚠️ **Trap.** Run the former name too: a name change produces a false zero.
⚠️ **Trap.** The absence of any trace for an entity claiming years of turnover is an independent finding.

### Step `g-doc-forensics` — Examination of the submitted files themselves

| | |
|---|---|
| axis | `a10_documents` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | creation and modification timestamps · template author · revision count · presence of an embedded signature · the verification link |
| **control** | ⭐ 21.08.2026 the analysis was run on a document of KNOWN provenance — a certified Netherlands trade register extract obtained 19.08.2026. The tool returned the file's author and producer matching the issuing authority, the chain of signing software and both timestamps, and flagged the incremental edits. By machine: python tools/doc_forensics.py <file>. |
| ⛔ an empty result does NOT mean | Absence of an embedded signature is not proof of forgery: many government portals issue a printed copy whose authenticity lives at a verification link. |

⚠️ **Trap.** Re-saving the original destroys the metadata. Work with a copy, take the fingerprint before starting work.
⚠️ **Trap.** ⭐ Axis moved into the global layer 20.08.2026 from the former _GLOBAL pack (verified 10.08.2026). The step identifier was preserved so links in country packs stay working.
⚠️ **Trap.** ⛔⛔ AN INCREMENTAL EDIT IS NOT A FORGERY. Measurement 21.08.2026 on a CERTAINLY GENUINE certified extract: the analysis flagged "subsequent saves on top of the original", because an electronic signature is added to the file precisely by incremental saving. Reading this marker as tampering is a direct path to falsely accusing a genuine document. The marker is meaningful only together with the answer to the question of WHAT exactly was added.
⚠️ **Trap.** ⚠️ Text overlaid on an image and several images on one page also occur in a genuine government extract: the form is drawn as an image, the content is printed on top.

### Step `g-parent-subsidiaries` — Subsidiary list in a listed parent company's annual report

| | |
|---|---|
| axis | `a3_owners` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | group membership · each company's jurisdiction · how many other group companies are in the same country |
| **control** | any known group must return a list |
| ⛔ an empty result does NOT mean | Absence from the list does not disprove the tie: lists are filed as of a date and may not include immaterial companies. |

⚠️ **Trap.** English names in the filing do not match the local registry names word for word.
⚠️ **Trap.** ⛔ CORRECTION 13.08.2026. For Chinese issuers the subsidiary list is filed as EXHIBIT 8.1 TO FORM 20-F, not Exhibit 21. Filtering by Exhibit 21 gives EXACTLY ZERO for them — and that zero means the wrong filter, not the absence of a group.
⚠️ **Trap.** Full-text search requires a filled-in request header, otherwise a 403 refusal. This is not a country block.
⚠️ **Trap.** ⭐ Axis moved into the global layer 20.08.2026 from the former _GLOBAL pack (verified 10.08.2026). The step identifier was preserved so links in country packs stay working.

### Step `g-merger-control` — Antitrust authority merger-clearance decisions

| | |
|---|---|
| axis | `a3_ubo` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | the ultimate controlling owner before and after · intermediate holding companies · a list of the group's local companies with a description of their activity · meeting of turnover thresholds |
| **control** | any large deal from recent years |
| ⛔ an empty result does NOT mean | Absence of a decision only means the deal was not subject to notification, or did not happen. |

⚠️ **Trap.** Turnover figures in the text are usually redacted; the value is in the mere fact of meeting the threshold and in the structure.
⚠️ **Trap.** ⭐ Axis moved into the global layer 20.08.2026 from the former _GLOBAL pack (verified 10.08.2026). The step identifier was preserved so links in country packs stay working.

### Step `g-customs-mirror` — Customs data of third countries naming a FOREIGN counterparty

| | |
|---|---|
| axis | `a6_operations` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 for the US manifest front ends and Colombia customs dumps |
| yields | the fact of shipments · counterparties · cargo description · volumes · shipper's address · sometimes an e-mail address |
| **control** | an exporter whose shipments were already established earlier must return the same shipments; additionally, the "city + product category" segment of the entity under review |
| ⛔ an empty result does NOT mean | An empty result proves the absence of COVERAGE for the route sooner than the absence of activity. Check at least three geographies. |

⚠️ **Trap.** The country name in the dataset may be in the local language: searching by the familiar spelling gives an almost clean zero and a false conclusion.
⚠️ **Trap.** Some commercial front ends ignore the search parameter and return the same answer to any query. A control is mandatory for each front end separately.
⚠️ **Trap.** One month of one country is not a claim of absence.
⚠️ **Trap.** The US manifest front end does not return a result outside the browser: the search page arrives as the same shell for any query. Checked 13.08.2026 — two different queries gave answers differing by 25 bytes. Open it with the browser.
⚠️ **Trap.** ⭐ Axis moved into the global layer 20.08.2026 from the former _GLOBAL pack (verified 10.08.2026). The step identifier was preserved so links in country packs stay working.

### Step `g-procurement-awards` — Public procurement award announcements in any country where the counterparty could have sold to the state

| | |
|---|---|
| axis | `a6_operations` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | the name as it appears in the buyer's document · address · contract amount · subject matter · trademark |
| **control** | a known state supplier |
| ⛔ an empty result does NOT mean | Absence only means the entity did not sell to the state in the countries checked. |

⚠️ **Trap.** ⭐ Axis moved into the global layer 20.08.2026 from the former _GLOBAL pack (verified 10.08.2026). The step identifier was preserved so links in country packs stay working.

### Step `g-serviced-office` — Checking stated addresses for serviced-office operators and counting entities at the address

| | |
|---|---|
| axis | `a1_identity` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | virtual or real address · number of entities at the address · cost of renting the address |
| **control** | the address of a known business centre |
| ⛔ an empty result does NOT mean | A serviced office is by itself lawful and common; what matters is the discrepancy between it and the claimed scale. |

⚠️ **Trap.** ⭐ Axis moved into the global layer 20.08.2026 from the former _GLOBAL pack (verified 10.08.2026). The step identifier was preserved so links in country packs stay working.

### Step `g-mandatory-membership` — Registers of associations whose membership is legally mandatory for the claimed activity

| | |
|---|---|
| axis | `a9_licence` |
| actor | run by a human — captcha, login, or rendering |
| access | image code · open from the EU |
| cost | 0 |
| yields | confirmation or refutation of the right to conduct the claimed activity |
| **control** | a large participant in the same sector |
| ⛔ an empty result does NOT mean | Membership in a voluntary association proves and disproves nothing. Only what is legally mandatory matters. |

⚠️ **Trap.** Paid international carrier networks and directories are not accreditation. A member badge proves a paid fee.
⚠️ **Trap.** ⭐ Axis moved into the global layer 20.08.2026 from the former _GLOBAL pack (verified 10.08.2026). The step identifier was preserved so links in country packs stay working.

### Step `zz-vet-third-country` — ⭐⭐ Third-country establishment register of the Federal Service for Veterinary and Phytosanitary Surveillance — an open list of establishments from any country certified to supply regulated goods

| | |
|---|---|
| axis | `a9_licence` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | the fact of whether the establishment holds supply clearance or not · the establishment number, name in Latin script AND in characters, address · types of certified activity — slaughter, cutting, storage, processing · the product list with commodity nomenclature codes · status with the order's number and date: permitted · temporary restrictions · certification suspended · removed · enhanced control · a country-and-product-group cut — how many of the country's establishments are certified and how many of them are cleared to supply as of the date |
| **control** | ⭐ Twofold, both mandatory. First: the city where the entity under review is located, in the name field — the output must be non-empty. Second: the same city in characters, because the register indexes BOTH scripts. Passed 21.08.2026 on a live control city: Latin script → 10 records, characters → 5. Additionally, an address-filter control: a control district → 2 records. |
| ⛔ an empty result does NOT mean | Absence of a record means the absence of CLEARANCE FOR THE ESTABLISHMENT, not bad faith on the entity's part. The register lists production sites — slaughterhouses, processing shops, cold stores — and NOT trading companies: a trading intermediary is naturally absent from it. The absence becomes meaningful only when the deal documents also fail to name a manufacturing establishment. |

⚠️ **Trap.** ⛔ SEARCH WITH AT LEAST SIX KEYS. Checked 21.08.2026: the full Latin name gave 0, the distinctive part — 8 records from other countries, the transliteration — 0, the character spelling — 0, the street address — 0, the district address — 2 unrelated. Searching with one key creates a false negative and is rightly challenged.
⚠️ **Trap.** ⭐ There are two independent filters: "Establishment name" and "Address". The address filter catches neighbouring companies in the same building.
⚠️ **Trap.** The register holds names in BOTH Latin script AND characters — a control is mandatory in both spellings, otherwise coverage is not proven.
⚠️ **Trap.** The total record count changes day to day: 14,642 on 20.08.2026 and 14,644 on 21.08.2026. Cite the number together with the date.
⚠️ **Trap.** Some statuses carry restriction dates — they show what changed in the sector right before the deal date.

### Step `zz-domain-whois-registry` — Direct query to the national whois service of the domain zone (for .nz — whois.srs.net.nz, port 43)

| | |
|---|---|
| axis | `a13_property` |
| actor | runs automatically |
| access | no login · open from the EU |
| cost | 0 |
| yields | T · h · e ·   · n · a · m · e · ' · s ·   · c · r · e · a · t · i · o · n ·   · d · a · t · e · , ·   · l · a · s · t · - · u · p · d · a · t · e ·   · d · a · t · e · , ·   · r · e · g · i · s · t · r · a · r · , ·   · n · a · m · e ·   · s · e · r · v · e · r · s ·   · a · n · d ·   · r · e · g · i · s · t · r · y ·   · S · T · A · T · U · S · E · S ·   · ( · s · e · r · v · e · r · H · o · l · d ·   · a · n · d ·   · p · r · o · h · i · b · i · t · i · o · n · s ·   · o · n ·   · t · r · a · n · s · f · e · r · , ·   · u · p · d · a · t · e · , ·   · r · e · n · e · w · a · l · , ·   · d · e · l · e · t · i · o · n · ) |
| **control** | The same query for a name known to be live in the same zone — must return a non-empty record without serverHold |
| ⛔ an empty result does NOT mean | not that the name does not exist, but that the zone responds differently |

⚠️ **Trap.** ⛔
⚠️ **Trap.**  
⚠️ **Trap.** N
⚠️ **Trap.** o
⚠️ **Trap.** t
⚠️ **Trap.**  
⚠️ **Trap.** e
⚠️ **Trap.** v
⚠️ **Trap.** e
⚠️ **Trap.** r
⚠️ **Trap.** y
⚠️ **Trap.**  
⚠️ **Trap.** z
⚠️ **Trap.** o
⚠️ **Trap.** n
⚠️ **Trap.** e
⚠️ **Trap.**  
⚠️ **Trap.** h
⚠️ **Trap.** a
⚠️ **Trap.** s
⚠️ **Trap.**  
⚠️ **Trap.** a
⚠️ **Trap.** n
⚠️ **Trap.**  
⚠️ **Trap.** R
⚠️ **Trap.** D
⚠️ **Trap.** A
⚠️ **Trap.** P
⚠️ **Trap.**  
⚠️ **Trap.** s
⚠️ **Trap.** e
⚠️ **Trap.** r
⚠️ **Trap.** v
⚠️ **Trap.** i
⚠️ **Trap.** c
⚠️ **Trap.** e
⚠️ **Trap.** :
⚠️ **Trap.**  
⚠️ **Trap.** f
⚠️ **Trap.** o
⚠️ **Trap.** r
⚠️ **Trap.**  
⚠️ **Trap.** .
⚠️ **Trap.** n
⚠️ **Trap.** z
⚠️ **Trap.** ,
⚠️ **Trap.**  
⚠️ **Trap.** r
⚠️ **Trap.** d
⚠️ **Trap.** a
⚠️ **Trap.** p
⚠️ **Trap.** .
⚠️ **Trap.** o
⚠️ **Trap.** r
⚠️ **Trap.** g
⚠️ **Trap.**  
⚠️ **Trap.** r
⚠️ **Trap.** e
⚠️ **Trap.** t
⚠️ **Trap.** u
⚠️ **Trap.** r
⚠️ **Trap.** n
⚠️ **Trap.** s
⚠️ **Trap.**  
⚠️ **Trap.** 4
⚠️ **Trap.** 0
⚠️ **Trap.** 4
⚠️ **Trap.** ,
⚠️ **Trap.**  
⚠️ **Trap.** r
⚠️ **Trap.** d
⚠️ **Trap.** a
⚠️ **Trap.** p
⚠️ **Trap.** .
⚠️ **Trap.** d
⚠️ **Trap.** n
⚠️ **Trap.** c
⚠️ **Trap.** .
⚠️ **Trap.** o
⚠️ **Trap.** r
⚠️ **Trap.** g
⚠️ **Trap.** .
⚠️ **Trap.** n
⚠️ **Trap.** z
⚠️ **Trap.**  
⚠️ **Trap.** i
⚠️ **Trap.** s
⚠️ **Trap.**  
⚠️ **Trap.** u
⚠️ **Trap.** n
⚠️ **Trap.** r
⚠️ **Trap.** e
⚠️ **Trap.** a
⚠️ **Trap.** c
⚠️ **Trap.** h
⚠️ **Trap.** a
⚠️ **Trap.** b
⚠️ **Trap.** l
⚠️ **Trap.** e
⚠️ **Trap.** .
⚠️ **Trap.**  
⚠️ **Trap.** A
⚠️ **Trap.** b
⚠️ **Trap.** s
⚠️ **Trap.** e
⚠️ **Trap.** n
⚠️ **Trap.** c
⚠️ **Trap.** e
⚠️ **Trap.**  
⚠️ **Trap.** o
⚠️ **Trap.** f
⚠️ **Trap.**  
⚠️ **Trap.** R
⚠️ **Trap.** D
⚠️ **Trap.** A
⚠️ **Trap.** P
⚠️ **Trap.**  
⚠️ **Trap.** d
⚠️ **Trap.** o
⚠️ **Trap.** e
⚠️ **Trap.** s
⚠️ **Trap.**  
⚠️ **Trap.** n
⚠️ **Trap.** o
⚠️ **Trap.** t
⚠️ **Trap.**  
⚠️ **Trap.** m
⚠️ **Trap.** e
⚠️ **Trap.** a
⚠️ **Trap.** n
⚠️ **Trap.**  
⚠️ **Trap.** a
⚠️ **Trap.** b
⚠️ **Trap.** s
⚠️ **Trap.** e
⚠️ **Trap.** n
⚠️ **Trap.** c
⚠️ **Trap.** e
⚠️ **Trap.**  
⚠️ **Trap.** o
⚠️ **Trap.** f
⚠️ **Trap.**  
⚠️ **Trap.** w
⚠️ **Trap.** h
⚠️ **Trap.** o
⚠️ **Trap.** i
⚠️ **Trap.** s
⚠️ **Trap.** .
⚠️ **Trap.**  
⚠️ **Trap.** ⛔
⚠️ **Trap.**  
⚠️ **Trap.** s
⚠️ **Trap.** e
⚠️ **Trap.** r
⚠️ **Trap.** v
⚠️ **Trap.** e
⚠️ **Trap.** r
⚠️ **Trap.** H
⚠️ **Trap.** o
⚠️ **Trap.** l
⚠️ **Trap.** d
⚠️ **Trap.**  
⚠️ **Trap.** m
⚠️ **Trap.** e
⚠️ **Trap.** a
⚠️ **Trap.** n
⚠️ **Trap.** s
⚠️ **Trap.**  
⚠️ **Trap.** t
⚠️ **Trap.** h
⚠️ **Trap.** e
⚠️ **Trap.**  
⚠️ **Trap.** n
⚠️ **Trap.** a
⚠️ **Trap.** m
⚠️ **Trap.** e
⚠️ **Trap.**  
⚠️ **Trap.** i
⚠️ **Trap.** s
⚠️ **Trap.**  
⚠️ **Trap.** h
⚠️ **Trap.** e
⚠️ **Trap.** l
⚠️ **Trap.** d
⚠️ **Trap.**  
⚠️ **Trap.** b
⚠️ **Trap.** y
⚠️ **Trap.**  
⚠️ **Trap.** t
⚠️ **Trap.** h
⚠️ **Trap.** e
⚠️ **Trap.**  
⚠️ **Trap.** r
⚠️ **Trap.** e
⚠️ **Trap.** g
⚠️ **Trap.** i
⚠️ **Trap.** s
⚠️ **Trap.** t
⚠️ **Trap.** r
⚠️ **Trap.** y
⚠️ **Trap.**  
⚠️ **Trap.** i
⚠️ **Trap.** t
⚠️ **Trap.** s
⚠️ **Trap.** e
⚠️ **Trap.** l
⚠️ **Trap.** f
⚠️ **Trap.** ,
⚠️ **Trap.**  
⚠️ **Trap.** n
⚠️ **Trap.** o
⚠️ **Trap.** t
⚠️ **Trap.**  
⚠️ **Trap.** r
⚠️ **Trap.** e
⚠️ **Trap.** l
⚠️ **Trap.** e
⚠️ **Trap.** a
⚠️ **Trap.** s
⚠️ **Trap.** e
⚠️ **Trap.** d
⚠️ **Trap.** :
⚠️ **Trap.**  
⚠️ **Trap.** t
⚠️ **Trap.** h
⚠️ **Trap.** e
⚠️ **Trap.**  
⚠️ **Trap.** n
⚠️ **Trap.** a
⚠️ **Trap.** m
⚠️ **Trap.** e
⚠️ **Trap.**  
⚠️ **Trap.** i
⚠️ **Trap.** s
⚠️ **Trap.**  
⚠️ **Trap.** n
⚠️ **Trap.** e
⚠️ **Trap.** i
⚠️ **Trap.** t
⚠️ **Trap.** h
⚠️ **Trap.** e
⚠️ **Trap.** r
⚠️ **Trap.**  
⚠️ **Trap.** t
⚠️ **Trap.** r
⚠️ **Trap.** a
⚠️ **Trap.** n
⚠️ **Trap.** s
⚠️ **Trap.** f
⚠️ **Trap.** e
⚠️ **Trap.** r
⚠️ **Trap.** r
⚠️ **Trap.** e
⚠️ **Trap.** d
⚠️ **Trap.**  
⚠️ **Trap.** n
⚠️ **Trap.** o
⚠️ **Trap.** r
⚠️ **Trap.**  
⚠️ **Trap.** d
⚠️ **Trap.** e
⚠️ **Trap.** l
⚠️ **Trap.** e
⚠️ **Trap.** t
⚠️ **Trap.** e
⚠️ **Trap.** d

## Authenticity verification and cross-checks

- The Legal Entity Identifier system — control on any large company: an address and a national registry identifier must be returned.
- Ownership relationships — control on a company with a known group: a non-empty list of subsidiaries must be returned.
- The offshore entity database — control on a common word: entities from several jurisdictions must be returned.
- Full-text search of US filings — control on a large international company.
- Sanctions lists — control names in every file.
- Open web search — a coverage control using neighbouring companies.

## Seasonal windows — miss it, wait for the next one

- The offshore entity database cuts off at 2020: it is a leak publication, not a live registry.
- The US filings archive runs from 2001.
- The certificate log shows only publicly issued certificates and does not see internal ones.

## Mirrors — where this country shows up in someone else's data

- The offshore entity dataset is kept locally in full: data/offshore/, snapshot 29.07.2026, 814,344 entities; search — tools/offshore.py, provenance — data/offshore/SOURCE.md. The result is reproducible from the file and does not depend on the front end.
- Sanctions lists and the offshore dataset are kept locally; the same approach extends to the development banks' lists.

## Deriving numbers from statutes

- The Legal Entity Identifier contains the national registry identifier and the entity's number in it — a ready-made bridge from the global layer into the national layer.
- The domain registration date and certificate dates give the age of the entity's presence independently of the registry.
- The number of jurisdictions where the entity secured trademark protection is an indicator of foreign-trade maturity.
- A composite name "name-A.name-B" resolving within name-B's zone, with a proven absence of a wildcard record, together with matching name servers across every domain in the circle, gives: the domains are set up at one hosting location by one administrator. The ownership of the domain names themselves does NOT follow from this.

## Documents the counterparty supplies itself

- The global layer is entirely free. There are no paid products in it.

## Not obtainable by anyone

- ⛔ The sanctions-and-PEP aggregator moved to a key requirement: machine access without a key returns a refusal.
- ⛔ The development banks' lists and the trademark databases are rendered by script — they are not captured automatically, only by an operator.
- ⛔ ⇒ None of these axes is fully closed: all of them can be obtained, the only question is whether automatically or by hand.

## Mandatory steps from the shared pack

Run alongside the country's own steps. Definitions — `data/playbooks/ZZ.json`.

| Step | Why in this country |
|---|---|
| `g-order-of-run` | ⭐ THE GLOBAL LAYER RUNS FIRST. It is cheaper than the national layer, machine-readable, and often gives the official name, address and group before the national registry even opens. In closed jurisdictions it is the only source of content. |
| `g-floor-of-content` | ⭐ THE FIFTEEN AXES OF THIS LAYER SET THE FLOOR FOR THE REPORT'S LENGTH. A filled-in section for one axis is 700 to 1,500 characters; the whole layer worked through gives 12,000–18,000 characters BEFORE the national section. |
| `g-identity-gate` | A name match in a worldwide database is not identification: confirm it with a second marker — address, national registry number, country or date. |
