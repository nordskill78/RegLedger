# Contributing to RegLedger

Thank you for considering a contribution. This project has one non-negotiable rule and a few practical ones.

## The rule: every source claim carries a positive control

A connector, a pack step, or a note that says "source X returns Y" is accepted only with a **positive control** — a named, publicly known entity that the source *must* return, so that an empty result can be told apart from a broken tool. Every built-in `--selftest` in `tools/` works this way; new code follows the same discipline.

## What we accept

- **New jurisdiction packs** (`data/playbooks/<ISO2>.json`) — follow `docs/JURISDICTION_PACK_TEMPLATE.md`. Each step needs `source`, `auth`, `geo`, `cost`, `null_means` and a `control` (or an honest `control_plan`). Run `python tools/playbook.py --check` before opening a pull request.
- **Connector fixes and additions** — see `docs/CONNECTOR_SPEC_TEMPLATE.md`. Read sources the way an ordinary visitor would; do not add code that bypasses access controls, CAPTCHAs, or published terms.
- **Identifier rules** for `tools/jurisdiction.py` — with reference codes of well-known public companies as controls, never private individuals.
- **Translations** of pack content (several packs are still in Russian; English is the target).

## What we do not accept

- Anything from a real, non-public verification case: names, identifiers, phone numbers, case or order references. Use well-known public companies as examples.
- Full copies of third-party datasets (sanctions lists, leak databases). Ship fetch instructions in `data/*/SOURCE.md`, not the data.
- Scoring rules, risk weights or verdict wording — out of scope, see `SCOPE.md`.

## Checks before a pull request

```bash
python tools/jurisdiction.py --selftest
python tools/uscc.py --selftest
python tools/playbook.py --selftest && python tools/playbook.py --check
python tools/run.py --selftest
python tools/sanctions.py --selftest
python tools/coverage.py --selftest
```

All six must pass. The same set runs in CI.

## Licence

By contributing you agree that your contribution is released under the MIT licence of this repository.
