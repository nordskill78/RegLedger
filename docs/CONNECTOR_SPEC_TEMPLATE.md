# SOURCE CONNECTOR — SPEC TEMPLATE (v1)
> One source = one connector = one file = one spec block below.
> The spec is written **before** the code and is filled in even for sources that are served manually. A manual source is a connector too — just with `retrieval_method: human_manual` and a human cost.

## Template

### Connector: `<jurisdiction>.<source>` — <official name of the authority/registry>

- **What it proves:** one sentence — exactly which fact this source establishes, and what it does NOT establish.
- **Input:** which identifiers it accepts (name / national ID / address), which of them is mandatory.
- **URL / endpoint:** exact address; for an API — the request format.
- **Preconditions:** authorization, payment, citizenship/residency, electronic signature. If "none" — say so.
- **Cost:** free / price per request / limits.
- **Legal regime:** whether automated access is permitted under the ToS; rate limit; whether `human_manual` is required.
- **Access etiquette:** a connector reads a source the way an ordinary visitor would — the same public pages or documented endpoints, at a human pace, with timeouts. A generic browser `User-Agent` is acceptable where the source serves its own front-end from that endpoint (e.g. `tools/bopa.py`); circumventing CAPTCHAs, logins, paywalls, IP blocks or published terms is not a connector, it is out of scope (see `CONTRIBUTING.md`).
- **Procedure:** step by step, including the mandatory content check (`content_check`) — exactly what must be present on the page/in the response for the result to count as retrieved.
- **What it emits:** which Evidence Ledger records, with which `engine_hooks`.
- **Failure modes:** what to do when unreachable, a CAPTCHA, a markup change, a name collision. ⛔ **Never emit a negative claim on a retrieval failure** — only `not_retrieved` with a reason.
- **Freshness:** how often the source is updated; what the data lag is.
- **Compensating control:** which other source covers the same risk if this one is unreachable.

---

## Filled-in example (quality benchmark)

### Connector: `PL.vat_whitelist` — Biała lista podatników VAT, Ministerstwo Finansów

- **What it proves:** VAT-payer status **and the taxpayer's official list of bank accounts** as of a specific date. It does NOT prove solvency, business reputation, or that goods exist.
- **Input:** NIP (10 digits) — mandatory. Alternatively REGON or an account number (reverse lookup: "whose account is this").
- **URL / endpoint:** `https://wl-api.mf.gov.pl/api/search/nip/{NIP}?date=YYYY-MM-DD` (public REST). Web interface: `https://wykaz.podatki.gov.pl/`
- **Preconditions:** none — no registration, no key, free.
- **Cost:** free. Request limits are documented by the operator — must be respected.
- **Legal regime:** an official public API, automated access is intended by the service's design. A request for a specific date is a mandatory parameter.
- **Procedure:**
  1. Validate the NIP format (10 digits + checksum) before the request.
  2. Query with `date` = the verification date (the registry is historical: it matters what the account **was on the payment date**).
  3. `content_check`: the response contains a non-empty `result.subject` with `statusVat` and `accountNumbers` fields. An empty response under HTTP 200 = `not_retrieved`.
  4. Save the `requestId` and `requestDateTime` from the response — this is the official identifier of the check and carries evidentiary value.
  5. Save the full JSON as an artifact.
- **What it emits:**
  - a `statusVat` record → `engine_hooks: ["L5.VAT_STATUS"]`;
  - a record with the list of accounts → `engine_hooks: ["PAYMENT.IBAN_VS_REGISTRY"]`;
  - when reconciled against a specific account from an invoice — a `match` / `no_match` record with `fatal_dependency` materiality.
- **Failure modes:** service unreachable / rate-limited / empty response → `not_retrieved` + reason. **Never assert "account not found" if no response was obtained** — these are different things: "account absent from the retrieved list" ≠ "list was not retrieved."
- **Freshness:** updated daily; supports querying a past date.
- **Compensating control:** none — a unique source. When it is unreachable, verifying an account in PL is **impossible**, and this must land in the "Unverified critical dependencies" section, not be passed over in silence.

⚠️ **Note on the scope of the conclusion.** A matching account proves that the account belongs to this taxpayer. It does **not** prove that you are talking to this specific taxpayer (see the sender-impersonation risk) or that the goods exist. A non-match, however, is a strong, near-binary negative signal.

---

## Connector fill-in priority (first wave)

| Priority | Connector | Why it's first |
|---|---|---|
| 1 | `PL.vat_whitelist` | The only check that gives a binary answer on an account; prevents the main loss scenario |
| 2 | `PL.krs_api` | Official Ministry of Justice API, free, a full company fingerprint including the bankruptcy section |
| 3 | `EU.vies` | EU-wide VAT number validation in one request; catches typos and fabricated numbers |
| 4 | `CZ.ares` + `CZ.vat_accounts` | A second registry with published accounts, plus an open API |
| 5 | `UK.companies_house` | Free API, a public beneficial-owner registry (PSC) — rare in Europe |
| 6 | `GLOBAL.opensanctions` | Sanctions and PEPs for companies and individuals, global coverage |
| 7 | `GLOBAL.gleif` | LEI + ownership hierarchy (Level 2), free; also catches a "stale" LEI as a signal |
| 8 | `AT.ediktsdatei` | Austrian insolvency, free |

The rest — as jurisdictions appear in real orders. **Do not fill in ahead of time.**
