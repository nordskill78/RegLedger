# Registration authorities: list and reachability map

A snapshot of the official registers of the world, taken from the public GLEIF list, plus a
reachability probe that RegLedger ran against their websites. **This is a reachability map, not a
verification of content.**

## What is in this folder

| File | What it is |
|---|---|
| `authorities.csv` | One row per register: GLEIF code, name, website, country codes, result of the reachability probe from Portugal, result of the re-test from other countries |
| `probe_portugal_2026-10-05.json` | Raw result of the probe from Portugal, one entry per distinct web address |
| `geo_check_2026-10-05.json` | Raw result of the re-test of suspicious addresses from check-host.net nodes (plus one positive control) |
| `../../scripts/authorities/` | The three scripts that produced the files: `fetch_list.py`, `probe_here.py`, `geo_check.py` |

## Source of the list

- GLEIF Registration Authorities List, read through the public API
  `https://api.gleif.org/api/v1/registration-authorities` on **2026-10-05**.
- **1,138 entries** (1,128 with a website, 969 distinct web addresses, 234 country codes; 3 entries
  have no country code). The list is defined by GLEIF, not by our choice of countries.
- The list changes. This is a dated snapshot; it has not been refreshed since.
- GLEIF describes its open data, including this list, as available under CC0
  (https://www.gleif.org/en/about/open-data). Check the live GLEIF terms before reuse. GLEIF does not
  endorse this repository, and none of this data should be read as provided or supported by GLEIF.

## What RegLedger added

1. **Probe from Portugal, 2026-10-05.** Each distinct web address was opened once (a failed
   connection retried once) with an honest robot name, `ProvenanceDiligence/1.0`. Result per address
   (969): `open` 616 · `http` (other server error) 117 · `timeout` 72 · `wall` (bot protection) 70 ·
   `dns` 50 · `ssl` 29 · `refused` 7 · `reset` 7 · `other` 1.
2. **Re-test from other places.** Addresses that failed by connection, or answered 403/451 without
   signs of bot protection, were re-tested from check-host.net nodes: in their own country where a
   node exists, and at seven locations (GB, US, SG, BR, IN, JP, DE). This separates "closed by
   country" from "dead for everybody". 108 registers were re-tested. Positive control: a licensing
   portal in Mid Devon (GB) that is known to answer only from inside the country.
3. A register is not "open" because its page answered. `open` means: a server answered with a page
   that is not a bot-protection wall. It does not mean records are searchable, free or complete.
   check-host.net counts a redirect (301/302) as success, so an answer from a node proves geography,
   not that a page with data opens.

## What this is not

- Not a verification of any register. No entry has a documented positive control on its records,
  except the single control above. Moving rows from "listed" to "verified" is the work described in
  the work plan in the main README.
- Not a count of "open data": `open` is about the website answering.
- Not a statement about which registers hold beneficial-owner, accounts or insolvency data.

## Provenance

The three scripts were drafted with an LLM-based coding assistant under the author's direction and
review, and run on 2026-10-05; the raw outputs are included unedited. The scripts use only the
Python standard library and `curl`. Re-run them from this folder's parent with
`python scripts/authorities/fetch_list.py`, then `probe_here.py`, then `geo_check.py` (the scripts
read and write `registers.json`, `probe_pt.json`, `geo_check.json` in the current directory).
