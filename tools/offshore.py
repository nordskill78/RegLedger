# -*- coding: utf-8 -*-
"""Search over the local copy of the worldwide offshore entities database (zz-icij-offshore axis).

The dataset lives entirely under data/offshore/: entities, officers, intermediaries,
addresses, and the relationships between them. The local copy removes two dependencies
on the storefront: triggering bot-protection and non-reproducible result sets. The result
here is reproducible from the file — same as with sanctions lists.

Three rules baked into this tool:
  1. This is a LEAK PUBLICATION, not a registry. Coverage cuts off at the year given
     in each record's valid_until field. An empty result does NOT mean the absence
     of offshore ties; a record does NOT mean wrongdoing.
  2. Jurisdiction codes in the dataset are INCONSISTENT: one jurisdiction lives under
     several codes (BVI/VGB/VG, SEY/SYC, PMA/PAN/PA). Filtering by a single code
     silently drops records — filter by the text description or by all codes at once.
  3. Identification by name match alone is forbidden: people and entities can share
     the same name. Confirm with an address, an intermediary, or another marker.

Usage:
    python tools/offshore.py --search "SUN CAPITAL"        search by name everywhere
    python tools/offshore.py --search "IVANOV" --kind officer
    python tools/offshore.py --node 10000035               node card with relationships
    python tools/offshore.py --stats                       dataset counters
    python tools/offshore.py --selftest                    positive control

File provenance and checksums — data/offshore/SOURCE.md.
"""
import argparse
import csv
import os
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
csv.field_size_limit(10 ** 8)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "offshore")

# file -> node kind, as shown in the result set
NODE_FILES = [
    ("nodes-entities.csv", "entity"),
    ("nodes-officers.csv", "officer"),
    ("nodes-intermediaries.csv", "intermediary"),
    ("nodes-others.csv", "other node"),
    ("nodes-addresses.csv", "address"),
]
REL_FILE = "relationships.csv"

# One jurisdiction — several codes (rule 2). List of closed jurisdictions
# where this ownership axis is the only one that exists.
CLOSED_JURIS = {
    "British Virgin Islands": {"BVI", "VGB", "VG"},
    "Panama": {"PMA", "PAN", "PA"},
    "Seychelles": {"SEY", "SYC"},
    "Belize": {"BLZ"},
}


def _path(fname):
    p = os.path.join(DATA, fname)
    if not os.path.exists(p):
        sys.exit(f"⛔ File not found: {p}. Fetch the dataset per data/offshore/SOURCE.md")
    return p


def _rows(fname):
    with open(_path(fname), encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            yield row


def _fmt(row, kind):
    """One result-set line: only populated fields, field name as in the file."""
    keep = ["node_id", "name", "original_name", "former_name", "jurisdiction",
            "jurisdiction_description", "company_type", "incorporation_date",
            "inactivation_date", "struck_off_date", "status", "service_provider",
            "ibcRUC", "address", "countries", "sourceID", "valid_until", "note"]
    parts = [f"[{kind}]"]
    for k in keep:
        v = (row.get(k) or "").strip()
        if v:
            parts.append(f"{k}={v}")
    return "  ".join(parts)


def search(term, kind, limit):
    """Case-insensitive substring search on name. For entities also checks
    former names — name changes are common offshore."""
    kind_map = {"entity": "nodes-entities.csv", "officer": "nodes-officers.csv",
                "intermediary": "nodes-intermediaries.csv", "other": "nodes-others.csv",
                "address": "nodes-addresses.csv"}
    needle = term.casefold()
    shown = 0
    for fname, label in NODE_FILES:
        if kind != "all" and kind_map[kind] != fname:
            continue
        if fname == "nodes-addresses.csv" and kind == "all":
            continue  # addresses are searched deliberately: --kind address
        for row in _rows(fname):
            hay = " ".join(filter(None, (row.get("name"), row.get("original_name"),
                                         row.get("former_name")))).casefold()
            if needle in hay:
                print(_fmt(row, label))
                shown += 1
                if shown >= limit:
                    print(f"… truncated at {limit}; narrow the query or raise --limit")
                    return shown
    if shown == 0:
        print("No matches. An empty result only means absence from the published "
              "datasets (see valid_until), not the absence of offshore ties.")
    return shown


def node_card(node_id):
    """Node card: its own record + all relationships with neighbors resolved."""
    me = None
    for fname, label in NODE_FILES:
        for row in _rows(fname):
            if row.get("node_id") == node_id:
                me = (row, label)
                break
        if me:
            break
    if not me:
        print(f"Node {node_id} not found in the dataset.")
        return
    print(_fmt(*me))
    edges = []
    for row in _rows(REL_FILE):
        if row["node_id_start"] == node_id or row["node_id_end"] == node_id:
            edges.append(row)
    if not edges:
        print("The node has no relationships.")
        return
    want = {r["node_id_end"] if r["node_id_start"] == node_id else r["node_id_start"]
            for r in edges}
    names = {}
    for fname, label in NODE_FILES:
        for row in _rows(fname):
            nid = row.get("node_id")
            if nid in want:
                names[nid] = (row.get("name") or row.get("address") or "?", label)
                if len(names) == len(want):
                    break
    print(f"— relationships ({len(edges)}):")
    for r in sorted(edges, key=lambda x: x["rel_type"]):
        other = r["node_id_end"] if r["node_id_start"] == node_id else r["node_id_start"]
        nm, lb = names.get(other, ("?", "?"))
        arrow = "→" if r["node_id_start"] == node_id else "←"
        extra = "  ".join(f"{k}={r[k]}" for k in ("link", "status", "start_date",
                                                  "end_date", "sourceID") if r.get(k))
        print(f"  {arrow} {r['rel_type']}: [{lb}] {nm} (node {other})  {extra}")


def stats():
    print("Dataset counters (data/offshore/):")
    juris = {}
    for fname, label in NODE_FILES:
        n = 0
        for row in _rows(fname):
            n += 1
            if fname == "nodes-entities.csv":
                j = row.get("jurisdiction") or "?"
                juris[j] = juris.get(j, 0) + 1
        print(f"  {fname}: {n} rows — {label}")
    n = sum(1 for _ in _rows(REL_FILE))
    print(f"  {REL_FILE}: {n} rows — relationships")
    print("Closed jurisdictions where this axis is the only one (sum across all codes on record):")
    for name, codes in CLOSED_JURIS.items():
        total = sum(juris.get(c, 0) for c in codes)
        detail = " + ".join(f"{c}:{juris.get(c, 0)}" for c in sorted(codes))
        print(f"  {name}: {total}  ({detail})")


def selftest():
    """Positive control: the tool must PROVE it can find something known
    to exist before its empty results can be trusted."""
    ok = True

    # 1. Volume: claimed coverage — over 810,000 entities.
    n_ent = sum(1 for _ in _rows("nodes-entities.csv"))
    good = n_ent >= 810_000
    ok &= good
    print(f"{'✅' if good else '⛔'} entities in the dataset: {n_ent} (threshold 810,000)")

    # 2. A known intermediary must be found (large one, from the first publication).
    hits = 0
    target = None
    for row in _rows("nodes-intermediaries.csv"):
        if "PORTCULLIS" in (row.get("name") or "").upper():
            hits += 1
            target = target or row["node_id"]
    good = hits >= 1
    ok &= good
    print(f"{'✅' if good else '⛔'} intermediary matching PORTCULLIS: {hits} records")

    # 3. Four closed jurisdictions are populated — accounting for inconsistent codes.
    juris = {}
    for row in _rows("nodes-entities.csv"):
        j = row.get("jurisdiction") or "?"
        juris[j] = juris.get(j, 0) + 1
    for name, codes in CLOSED_JURIS.items():
        total = sum(juris.get(c, 0) for c in codes)
        good = total > 0
        ok &= good
        print(f"{'✅' if good else '⛔'} {name}: {total} entities")

    # 4. The known intermediary must have relationships.
    if target:
        n_edges = sum(1 for r in _rows(REL_FILE)
                      if target in (r["node_id_start"], r["node_id_end"]))
        good = n_edges >= 1
        ok &= good
        print(f"{'✅' if good else '⛔'} relationships for node {target}: {n_edges}")

    print("✅ self-test passed" if ok else "⛔ SELF-TEST FAILED")
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser(description="Search over the local offshore entities dataset")
    ap.add_argument("--search", metavar="NAME", help="substring search on name")
    ap.add_argument("--kind", default="all",
                    choices=["all", "entity", "officer", "intermediary", "other", "address"],
                    help="where to search (default: everywhere except addresses)")
    ap.add_argument("--limit", type=int, default=50, help="result set cap (50)")
    ap.add_argument("--node", metavar="ID", help="node card with relationships")
    ap.add_argument("--stats", action="store_true", help="dataset counters")
    ap.add_argument("--selftest", action="store_true", help="positive control")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.search:
        search(a.search, a.kind, a.limit)
    elif a.node:
        node_card(a.node)
    elif a.stats:
        stats()
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
