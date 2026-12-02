# Offshore Leaks dataset

The dataset is **not distributed with this repository**. `tools/offshore.py` reads
the CSV export of the **ICIJ Offshore Leaks Database** (International Consortium
of Investigative Journalists), which covers Offshore Leaks (2013), Panama Papers
(2016), Bahamas Leaks (2016), Paradise Papers (2017) and Pandora Papers (2021).

## How to get it

1. Open the ICIJ download page: https://offshoreleaks.icij.org/pages/database
2. Download the CSV archive (`full-oldb.LATEST.zip`) linked there.
3. Unpack it into this directory. `tools/offshore.py` expects these files here:
   - `nodes-entities.csv`
   - `nodes-officers.csv`
   - `nodes-intermediaries.csv`
   - `nodes-others.csv`
   - `nodes-addresses.csv`
   - `relationships.csv`
4. Run `python tools/offshore.py --selftest` — the positive control requires the
   full dataset (≥ 810,000 entities) and a known entity name to be found.

The files are ignored by git (`.gitignore`), so a download never ends up in a commit.

## Licence and attribution (from the ICIJ page)

The ICIJ Offshore Leaks Database is licensed under the Open Database License
(ODbL 1.0) and its contents under Creative Commons Attribution-ShareAlike 3.0.
ICIJ asks that the International Consortium of Investigative Journalists is
always cited when the data is used. Read ICIJ's disclaimer before drawing any
conclusion from a match: inclusion in the database does not imply improper
conduct, and many people and entities share the same or similar names — confirm
identity by address or other identifiers, which is exactly what the evidence
ledger in this toolkit is for.
