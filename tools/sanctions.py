# -*- coding: utf-8 -*-
"""Lookup against local copies of sanctions lists. Result is reproducible per file.

    python tools/sanctions.py --search "QUDRAH" --search "1010365366"
    python tools/sanctions.py --selftest      # positive control for each file
    python tools/sanctions.py --dates         # dump dates and checksums

Rule: a partial match on a common word is reviewed LINE BY LINE, not just counted.
The tool prints the lines; the human decides.

Seven export-control-axis lists (spec.md §6) were added alongside the original
OFAC/EU_FSF ones. The delimiter is not stored in the structure: `scan()` searches
the raw file line regardless of delimiter (same as before for OFAC/EU_FSF), so the
delimiter column was dropped from FILES as unused — it is needed neither for search
nor for the selftest. List snapshot dates live in MANIFEST.json (same directory as
the lists in use), not in this file.

Directory: if data/sanctions/ holds at least one real full list (any file from
FILES), that directory is used as-is; otherwise the tool falls back to
data/sanctions/samples/ and prints the SAMPLE DATA warning — see SOURCE.md.
"""
import argparse, csv, glob, hashlib, json, os, sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

csv.field_size_limit(10 ** 9)
BASE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "sanctions")
SAMPLES_DIR = os.path.join(BASE_DIR, "samples")

# file -> control name known to be present
FILES = {
    "OFAC_SDN.CSV":       "AEROCARIBBEAN",
    "OFAC_ALT.CSV":       "AERO-CARIBBEAN",
    "OFAC_CONS_PRIM.CSV": "AVIATION INDUSTRY CORPORATION",
    "OFAC_CONS_ALT.CSV":  "AVIC",
    "EU_FSF.csv":         "AL-QAIDA",
    # seven §6 lists (US, UK, EU Annex IV, CH, UN, AU — live; Canada does not load,
    # JP METI returns 403 from this network and has no file, so it's not in FILES)
    "US_CSL.csv":         "Huawei Technologies",
    "UK_FCDO.csv":        "AL-QAIDA",
    "EU_ANNEX_IV.csv":    "JSC Kalashnikov",
    "CH_SECO.csv":        "Rosneft",
    "UN_CONSOLIDATED.csv": "AL-QAIDA",
    "AU_DFAT.csv":        "PROMSVYAZBANK",
}

# data/sanctions/ holds real full lists once a contributor downloads them (per
# SOURCE.md); until then, fall back to the bundled data/sanctions/samples/.
DIR = BASE_DIR if any(os.path.exists(os.path.join(BASE_DIR, name)) for name in FILES) else SAMPLES_DIR
MANIFEST_PATH = os.path.join(DIR, "MANIFEST.json")


SAMPLE_MARKER = "# SAMPLE DATA"


def is_sample(name):
    """True if the file carries the sample marker in its first line (SOURCE.md §Sample data)."""
    path = os.path.join(DIR, name)
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        first = fh.readline()
    return first.strip().startswith(SAMPLE_MARKER)


def rows(name):
    path = os.path.join(DIR, name)
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as fh:
        for n, line in enumerate(fh, 1):
            yield n, line


def scan(needle):
    up = needle.upper()
    hits = {}
    for name in FILES:
        out = [(n, line.rstrip()) for n, line in rows(name) if up in line.upper()]
        hits[name] = out
    return hits


def load_manifest():
    if not os.path.exists(MANIFEST_PATH):
        return {}
    with open(MANIFEST_PATH, encoding="utf-8") as fh:
        data = json.load(fh)
    return {rec["file"]: rec for rec in data.get("files", [])}


def print_dates():
    manifest = load_manifest()
    for name in FILES:
        path = os.path.join(DIR, name)
        if not os.path.exists(path):
            print("%-22s MISSING" % name)
            continue
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
        print("%-22s %10d bytes  sha256:%s" % (name, os.path.getsize(path), h))
        rec = manifest.get(name)
        if rec:
            date = rec.get("date_in_file") or rec.get("http_date") or "?"
            src = "date in file" if rec.get("date_in_file") else "HTTP header " + (rec.get("http_date_header") or "")
            print("    snapshot: %s (%s)  source: %s" % (date, src, rec.get("source_url", "")))
    # original behavior: the EU_FSF publication date is read directly from the file's first lines
    eu_fsf_path = os.path.join(DIR, "EU_FSF.csv")
    if os.path.exists(eu_fsf_path):
        with open(eu_fsf_path, encoding="utf-8-sig") as fh:
            fh.readline()
            print("European Union list publication date:", fh.readline().split(";")[0])
    manifest_files = set(manifest.keys())
    unknown = manifest_files - set(FILES.keys())
    if unknown:
        print("\nMANIFEST has files outside FILES:", ", ".join(sorted(unknown)))


def main():
    p = argparse.ArgumentParser(description="Lookup against local sanctions lists (data/sanctions/, falling back to data/sanctions/samples/ when no full list is present)")
    p.add_argument("--search", action="append", default=[], metavar="KEY")
    p.add_argument("--limit", type=int, default=12, help="lines per file in the result set")
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--dates", action="store_true")
    a = p.parse_args()

    if a.dates or not (a.search or a.selftest):
        print_dates()

    if a.selftest:
        ok = True
        any_sample = False
        for name, ctrl in FILES.items():
            path = os.path.join(DIR, name)
            if not os.path.exists(path):
                print("❌", "%s: file missing" % name)
                ok = False
                continue
            sample = is_sample(name)
            any_sample = any_sample or sample
            n = len(scan(ctrl)[name])
            tag = " [SAMPLE]" if sample else ""
            print(("✅" if n else "❌"), "%s%s: control «%s» — %d lines" % (name, tag, ctrl, n))
            ok &= bool(n)
        if any_sample:
            print("⚠️  SAMPLE DATA — download full lists per SOURCE.md")
        print("✅ selftest passed" if ok else "❌ SELFTEST FAILED")
        if not ok:
            sys.exit(1)

    for needle in a.search:
        print("\n=== KEY: %s ===" % needle)
        total = 0
        for name, out in scan(needle).items():
            total += len(out)
            print("  %-20s %d" % (name, len(out)))
            for n, line in out[:a.limit]:
                print("      line %d: %s" % (n, line[:220]))
            if len(out) > a.limit:
                print("      … %d more lines" % (len(out) - a.limit))
        if total == 0:
            print("  no matches in any file")


if __name__ == "__main__":
    main()
