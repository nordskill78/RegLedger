# EVIDENCE LEDGER — RECORD SCHEMA (v1)
> Record schema for counterparty due diligence. Invariants 1–7 are the policy the schema encodes; a validator that enforces them mechanically is roadmap item 1 (see `README.md`).
> Purpose: make every fact in the report traceable back to its primary source — and make **the absence of a fact as full-fledged a result** as its presence.

## Invariants (violation = the report is not issued)
1. **No source — no fact.** Any claim with status `verified` carries a primary source, a date, and an artifact (screenshot / saved response).
2. **A record is never edited, only superseded** (`superseded_by`). The verification history is fully reconstructible.
3. **`not_retrieved` is a first-class record.** An unreachable source produces a record, not a gap. These records mechanically populate the "Unverified critical dependencies" section.
4. **HTTP 200 ≠ data retrieved.** The `content_check` field is mandatory: a placeholder page, a CAPTCHA, or an empty result under a 200 status is `not_retrieved`.
5. **An LLM is never the author of a fact.** Allowed `retrieval_method` values: `api`, `browser`, `http`, `human_manual`, `subject_supplied`. `llm_*` values do not exist, by design.
6. **A negative result may only be asserted once the page has been successfully retrieved.** If the registry did not open, that is `not_retrieved`, NOT "no records found." (A documented error class from live use: with an unreachable source, a language model invented a nonexistent company — which is why invariant 5 exists.)
7. **Measurements are not mixed:** source reliability ≠ fact veracity ≠ materiality ≠ hypothesis probability. Provenance weighs the evidence, but does not assign a risk probability.

## Record schema (JSON, append-only, folder under review)

```json
{
  "id": "ev-2026-08-06-004",
  "case_id": "case-2026-08-06-001",
  "claim": "Poland's official VAT-payer registry for NIP 0000000000 lists 10 bank accounts, all 26-digit Polish NRB numbers",
  "claim_type": "registry_positive",
  "//claim_type": "registry_positive | registry_negative | document | observation | counterparty_statement | third_party_claim",

  "subject": {
    "kind": "company",
    "name": "Example Sp. z o.o.",
    "jurisdiction": "PL",
    "ids": { "NIP": "0000000000", "KRS": "0000000000", "REGON": "000000000" }
  },

  "source": {
    "name": "Biała lista podatników VAT (Ministerstwo Finansów)",
    "url": "https://wl-api.mf.gov.pl/api/search/nip/0000000000?date=2026-08-06",
    "query": "NIP 0000000000",
    "accessed_at": "2026-08-06T19:29:18Z",
    "retrieval_method": "api",
    "//retrieval_method": "api | browser | http | human_manual | subject_supplied",
    "http_status": 200,
    "content_check": "json_payload_with_expected_fields",
    "artifact": "artifacts/ev-004-response.json",
    "request_id": "LR2Tg-9876jj6"
  },

  "veracity": "verified",
  "//veracity": "verified | inferred | weak | unverified | not_retrieved",
  "source_reliability": "official_registry",
  "//source_reliability": "official_registry | regulator | court | commercial_db | platform | subject_self_declared | counterparty_claim | anonymous",
  "materiality": "fatal_dependency",
  "//materiality": "fatal_dependency | material | context",

  "engine_hooks": ["L5.ACCOUNT_MATCH", "PAYMENT.IBAN_VS_REGISTRY"],
  "contradicts": ["ev-2026-08-06-001"],
  "superseded_by": null,
  "analyst_initials": null,
  "//analyst_initials": "filled in by a human at the sign-off stage, if the fact was re-verified manually"
}
```

## Record for an unreachable source (mandatory template)

```json
{
  "id": "ev-2026-08-06-011",
  "claim": "Check in the Krajowy Rejestr Zadłużonych was not performed",
  "claim_type": "registry_negative",
  "source": {
    "name": "Krajowy Rejestr Zadłużonych",
    "url": "https://krz.ms.gov.pl/",
    "accessed_at": "2026-08-06T19:40:00Z",
    "retrieval_method": "browser",
    "http_status": 403,
    "content_check": "blocked_by_security_service",
    "artifact": "artifacts/ev-011-block.png"
  },
  "veracity": "not_retrieved",
  "materiality": "material",
  "compensating_control": "Section 6 of the KRS extract (liquidation/bankruptcy) was obtained from the official API and is empty — it covers the same risk",
  "engine_hooks": ["L1.INSOLVENCY"]
}
```

⚠️ Note the `compensating_control` field: an unreachable source does not always mean a hole in the report — but the substitute must be named explicitly, not implied.

## Ledger-to-report translation (deterministic, no LLM involved)
| What's in the ledger | Where it lands in the report |
|---|---|
| `veracity: verified` + `materiality: fatal_dependency` + a rule fired | "Blockers" section / STOP verdict |
| `verified` + `material` | "Material risks" section |
| `inferred` / `weak` + `material` | "Requires confirmation" section + a specific request to the counterparty |
| `not_retrieved` (without `compensating_control`) | **"Unverified critical dependencies"** section |
| `contradicts` non-empty | "Data contradictions" section — the strongest signal; in the analyzed case it was precisely the "invoice account ↔ government registry accounts" contradiction that was decisive |

## Conflict rule
If two records contradict each other, the record with the higher `source_reliability` wins; on a tie, the more recent one by `accessed_at` wins. The losing record is **not deleted** and must still be shown in the report: a discrepancy between sources is itself a finding.
