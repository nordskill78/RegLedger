# -*- coding: utf-8 -*-
"""Capability declaration by jurisdiction — the portal's base primitive.

Answers the question "what can we verify in country X, and what can no one
verify". Reads data/jurisdictions.csv. A country missing from the registry is
not a refusal: the unfamiliar-jurisdiction resolution procedure is printed
instead (docs/COVERAGE_MODEL.md).

Usage:
    python tools/coverage.py PL          declaration for a country
    python tools/coverage.py PL --public public edition (no internal notes)
    python tools/coverage.py --summary   worldwide coverage summary
    python tools/coverage.py --gaps      what to verify by hand first
"""
import csv
import io
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(BASE, "data", "jurisdictions.csv")

# Verification axes. Key -> (registry column, title, what to demand if unavailable)
AXES = [
    ("a1_identity", "Existence and identity",
     "a registry extract from the counterparty itself with the registration number"),
    ("a2_status", "Current registry status",
     "a fresh extract dated no older than 30 days"),
    ("a3_owners", "Legal owners (members, shareholders)",
     "an extract listing members, or a shareholder register certified by the company"),
    ("a3_ubo", "Ultimate beneficial owners",
     "a written statement of beneficial owners, which the counterparty is obliged "
     "to maintain; a refusal to provide it is itself a signal"),
    ("a4_financials", "Financial statements",
     "the latest filed statements or an audit report"),
    ("a5_insolvency", "Insolvency and enforcement proceedings",
     "a certificate of no proceedings and a contractual warranty"),
    ("a6_litigation", "Litigation",
     "a warranty of no material disputes with liability for inaccuracy"),
    ("a8_bank_account", "Bank account ownership",
     "VOICE CONFIRMATION OF BANK DETAILS via the phone number from the registry, "
     "not from a letter; plus a bank statement of the account holder"),
    ("a9_licence", "Declared licences and regulated status",
     "the licence number and regulator name in writing — then verified by us"),
]

# Axes independent of jurisdiction: work anywhere in the world
GLOBAL_AXES = [
    ("A7", "Sanctions, restrictive measures, regulator warnings",
     "consolidated international datasets"),
    ("A10", "Forensics on submitted documents",
     "examination of the file itself — the country of registration is irrelevant"),
]

TIER_TEXT = {
    "T0": ("automatic", "Open machine access: retrieved immediately."),
    "T1": ("automatic", "Open source: retrieved immediately."),
    "T2": ("paid", "The source is paid or requires registration. "
                   "Performed on request, cost is passed through."),
    "T3": ("via a local agent",
           "Not obtainable remotely. Closed only by a local lawyer or agent — "
           "a separate paid option."),
    "T4": ("NOT OBTAINABLE BY ANYONE",
           "Not published and not disclosed to anyone, including any paid service."),
}

STATUS_TEXT = {
    "VERIFIED": "verified live — sources opened by us, positive control passed",
    "SOURCED": "sourced — confirmed by an official source; live control scheduled",
    "PARTIAL": "partially verified — key axes checked live, the rest profiled by legal family",
    "ASSUMED": "profiled — mapped from the legal-family profile, live verification pending",
}
STATUS_ORDER = ("VERIFIED", "SOURCED", "PARTIAL", "ASSUMED")

RESOLUTION = """\
The country is missing from the jurisdiction registry. This is not a refusal.

The unfamiliar-jurisdiction resolution procedure starts (docs/COVERAGE_MODEL.md):
  1. Global identity anchor: LEI, and for EU/EEA also VIES and BRIS.
     Identity is fixed by the registration number, never by name.
  2. Look up the country's primary registry via lists of official registries.
  3. Positive control on the found registry: a known major company from that
     country is required to be found there. If it is not found, the source is
     declared NOT OBTAINED, not "no data".
  4. Fill in the matrix across ten axes, noting the availability tier for each.
  5. Issue the capability declaration to the requester.
  6. Record a row in data/jurisdictions.csv with the date and a VERIFIED flag.

Turnaround: hours. Paid for by the first order for that country, then
available to every later requester for free.

BEFORE THE PROCEDURE COMPLETES, the following already work anywhere in the world:
  A7  — sanctions, restrictive measures, regulator warnings
  A10 — forensics on submitted documents
"""


def load():
    rows = {}
    with io.open(REGISTRY, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            rows[r["iso2"].strip().upper()] = r
    return rows


def declare(code, public=False):
    rows = load()
    row = rows.get(code.upper())
    out = []
    if row is None:
        out.append("COUNTRY: %s" % code.upper())
        out.append("")
        out.append(RESOLUTION)
        return "\n".join(out)

    out.append("CAPABILITY DECLARATION — %s (%s)" % (row["name_en"], row["iso2"]))
    if not public:
        out.append("Row reliability: %s — %s"
                   % (row["status"], STATUS_TEXT.get(row["status"], "")))
        out.append("Verified on: %s" % row["checked"])
    out.append("=" * 72)

    buckets = {"T0": [], "T1": [], "T2": [], "T3": [], "T4": []}
    for key, title, demand in AXES:
        buckets[row[key]].append((title, demand))

    out.append("")
    out.append("VERIFIED IMMEDIATELY, INCLUDED IN THE AUDIT:")
    auto = buckets["T0"] + buckets["T1"]
    if auto:
        for title, _ in auto:
            out.append("  + %s" % title)
    else:
        out.append("  (no automatic sources established for this country)")
    for _, title, how in GLOBAL_AXES:
        out.append("  + %s — %s" % (title, how))

    if buckets["T2"]:
        out.append("")
        out.append("AVAILABLE FOR A FEE, ON SEPARATE REQUEST:")
        for title, _ in buckets["T2"]:
            out.append("  $ %s" % title)

    if buckets["T3"]:
        out.append("")
        out.append("NOT OBTAINABLE REMOTELY — only via a local agent:")
        for title, demand in buckets["T3"]:
            out.append("  ! %s" % title)
            out.append("      if not ordering this — demand: %s" % demand)

    if buckets["T4"]:
        out.append("")
        out.append("NOT OBTAINABLE BY ANYONE, INCLUDING ANY PAID SERVICE:")
        for title, demand in buckets["T4"]:
            out.append("  X %s" % title)
            out.append("      your step: demand %s" % demand)

    if row["a8_bank_account"] in ("T0", "T1"):
        out.append("")
        out.append("*** KEY CAPABILITY: the state publishes bank accounts.")
        out.append("    The invoice's account is matched against the official list — "
                   "the answer is binary, not an estimate.")

    if row.get("note"):
        out.append("")
        out.append("Notes: %s" % row["note"])

    if not public and row["status"] == "ASSUMED":
        out.append("")
        out.append("NOTE: this row is a legal-family profile. Run the resolution "
                   "procedure (docs/COVERAGE_MODEL.md) to promote it to VERIFIED "
                   "before relying on it.")
    return "\n".join(out)


def summary():
    rows = load()
    out = ["COVERAGE SUMMARY — %d jurisdictions in the registry" % len(rows), "=" * 72, ""]
    by_status = {}
    for r in rows.values():
        by_status[r["status"]] = by_status.get(r["status"], 0) + 1
    for k in STATUS_ORDER:
        if k in by_status:
            out.append("%-10s %3d — %s" % (k, by_status[k], STATUS_TEXT[k]))
    out.append("")
    out.append("AVAILABILITY BY AXIS (number of jurisdictions in the registry):")
    out.append("%-42s %5s %5s %5s %5s %5s" % ("axis", "T0", "T1", "T2", "T3", "T4"))
    for key, title, _ in AXES:
        c = {t: 0 for t in TIER_TEXT}
        for r in rows.values():
            c[r[key]] = c.get(r[key], 0) + 1
        out.append("%-42s %5d %5d %5d %5d %5d"
                   % (title[:42], c["T0"], c["T1"], c["T2"], c["T3"], c["T4"]))
    out.append("")
    def named(key):
        # asterisk = value not verified by hand, taken from the legal-family profile
        return ", ".join(r["name_en"] + ("*" if r["status"] == "ASSUMED" else "")
                         for r in rows.values() if r[key] in ("T0", "T1"))

    out.append("State publishes bank accounts: %s" % (named("a8_bank_account") or "none"))
    out.append("Beneficial owners publicly available: %s" % (named("a3_ubo") or "none"))
    out.append("")
    out.append("* — value from the legal-family profile; live verification pending.")
    return "\n".join(out)


def gaps():
    rows = load()
    todo = [r for r in rows.values() if r["status"] == "ASSUMED"]
    out = ["PENDING LIVE VERIFICATION — %d jurisdictions" % len(todo), "=" * 72, "",
           "Order: highest-assumed-availability jurisdictions first —",
           "verification is cheap there and the reliability gain is largest.", ""]
    todo.sort(key=lambda r: sum(int(r[k][1]) for k, _, _ in AXES))
    for r in todo:
        score = sum(int(r[k][1]) for k, _, _ in AXES)
        out.append("  %-28s %s  (total closedness %d)"
                   % (r["name_en"], r["iso2"], score))
    return "\n".join(out)


def selftest():
    """Positive control: the registry must be wide enough and free of axis
    values outside the allowed T0..T4 set — otherwise summary()/declare()
    would silently replicate garbage across all 90+ jurisdictions."""
    fails = []
    rows = load()
    n = len(rows)
    if n < 80:
        fails.append("fewer than 80 jurisdictions in the registry: %d" % n)

    allowed = set(TIER_TEXT)
    axis_keys = [k for k, _, _ in AXES]
    bad_axis = []
    bad_status = []
    for code, r in rows.items():
        for k in axis_keys:
            if r.get(k) not in allowed:
                bad_axis.append("%s.%s=%r" % (code, k, r.get(k)))
        if r.get("status") not in STATUS_TEXT:
            bad_status.append("%s: %r" % (code, r.get("status")))
    if bad_axis:
        fails.append("axis values outside the T0..T4 set: %d (e.g. %s)"
                     % (len(bad_axis), ", ".join(bad_axis[:5])))
    if bad_status:
        fails.append("status values outside the dictionary: %d (e.g. %s)"
                     % (len(bad_status), ", ".join(bad_status[:5])))

    if fails:
        print("SELFTEST FAILED — %d complaint(s)" % len(fails))
        for f in fails:
            print("   - %s" % f)
        return 1
    print("Selftest passed: %d jurisdictions (threshold 80), %d axes per row, "
         "all values within the allowed T0..T4 set, all statuses from the dictionary."
         % (n, len(axis_keys)))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:]]
    if "--selftest" in args:
        sys.exit(selftest())
    elif not args or "--summary" in args:
        print(summary())
    elif "--gaps" in args:
        print(gaps())
    else:
        print(declare(args[0], public="--public" in args))
