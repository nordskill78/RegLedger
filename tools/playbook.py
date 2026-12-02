# -*- coding: utf-8 -*-
"""
Algorithm base by jurisdiction: an operational layer on top of jurisdictions/.

Files `jurisdictions/<ISO2>.md` answer the question "what can, in principle,
be obtained in this country". This layer answers the question "how exactly, by whom,
at what cost, with what control, and what an empty result does NOT mean".

The difference is fundamental: the first is a map, the second is the route actually taken.

    python tools/playbook.py --algo TR         route for a country
    python tools/playbook.py --controls TR     control checkpoints only
    python tools/playbook.py --check           validate all packs
    python tools/playbook.py --coverage        which countries have a pack
    python tools/playbook.py --stale           packs due for re-verification
    python tools/playbook.py --selftest        self-check of the validator itself
"""
import argparse
import datetime as _dt
import json
import os
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKS = os.path.join(BASE, "data", "playbooks")

ACTORS = {
    "auto": "runs automatically",
    "operator": "run by a human — captcha, login, or rendering",
    "local": "run by an in-country operative",
    "subject": "supplied by the counterparty itself, verified by us",
}
AUTH = {"none": "no login", "captcha": "image code", "account": "free registration",
        "egov": "login via government system", "paid": "paid subscription"}
GEO = {"ok": "open from the EU", "blocked": "geo-blocked from the EU",
       "flaky": "intermittent"}

REQUIRED_STEP = ("id", "axis", "source", "actor", "auth", "geo", "cost",
                 "yields", "null_means")
# A step that searches for something must carry a control checkpoint. A step that
# merely reads a document is exempt: there is nothing to search for, so a false
# negative is impossible.
SEARCHING = ("search", "query", "lookup")


def packs():
    if not os.path.isdir(PACKS):
        return []
    return sorted(f for f in os.listdir(PACKS) if f.endswith(".json"))


def load(name):
    with open(os.path.join(PACKS, name), encoding="utf-8") as fh:
        return json.load(fh)


def validate(name):
    bad = []
    try:
        p = load(name)
    except Exception as e:
        return ["%s: unreadable (%s)" % (name, str(e)[:60])]
    for f in ("iso2", "verified", "steps"):
        if not p.get(f):
            bad.append("%s: missing field '%s'" % (name, f))
    seen = set()
    for i, s in enumerate(p.get("steps", [])):
        tag = "%s step %s" % (name, s.get("id", "#%d" % i))
        for f in REQUIRED_STEP:
            if f not in s or s[f] in ("", None, []):
                bad.append("%s: missing field '%s'" % (tag, f))
        if s.get("id") in seen:
            bad.append("%s: duplicate step id" % tag)
        seen.add(s.get("id"))
        if s.get("actor") not in ACTORS:
            bad.append("%s: unknown actor '%s'" % (tag, s.get("actor")))
        if s.get("auth") not in AUTH:
            bad.append("%s: unknown access barrier '%s'" % (tag, s.get("auth")))
        if s.get("geo") not in GEO:
            bad.append("%s: unknown availability '%s'" % (tag, s.get("geo")))
        if s.get("kind") in SEARCHING and not s.get("control"):
            bad.append("%s: search step without a control checkpoint" % tag)
        # A step without control is allowed ONLY while the product has never once
        # been obtained, and in that case it must carry a control plan: what will
        # close it and on what basis. A silent gap and a deliberately open step
        # are different things.
        if not s.get("control") and not s.get("control_plan"):
            bad.append("%s: neither a control checkpoint nor a control plan" % tag)
    return bad


def render(iso2):
    name = iso2.upper() + ".json"
    if name not in packs():
        print("No pack for country %s. Available: %s" % (iso2.upper(),
              ", ".join(f[:-5] for f in packs()) or "none"))
        return 1
    p = load(name)
    print("VERIFICATION ROUTE — %s (%s)" % (p.get("name", p["iso2"]), p["iso2"]))
    print("Pack verified: %s" % p["verified"])
    print("=" * 74)

    if p.get("identity_rules"):
        print("\nOFFLINE IDENTITY CROSS-CHECK — before querying sources")
        for r in p["identity_rules"]:
            print("  · %s" % r)

    print("\nROUTE")
    for s in sorted(p["steps"], key=lambda x: x.get("order", 999)):
        print("\n[%s] %s" % (s["id"], s["source"]))
        print("    axis: %-14s actor: %-42s" % (s["axis"], ACTORS[s["actor"]]))
        print("    access: %-22s %-26s cost: %s"
              % (AUTH[s["auth"]], GEO[s["geo"]], s["cost"]))
        print("    yields: %s" % ", ".join(s["yields"]))
        if s.get("control"):
            print("    control: %s" % s["control"])
        elif s.get("control_plan"):
            print("    control PLAN: %s" % s["control_plan"])
        print("    an empty result does NOT mean: %s" % s["null_means"])
        for t in s.get("traps", []):
            print("    TRAP: %s" % t)
        if s.get("legal_basis"):
            print("    legal basis for access: %s" % s["legal_basis"])

    for key, title in (("verify_endpoints", "DOCUMENT AUTHENTICITY VERIFICATION"),
                       ("windows", "SEASONAL WINDOWS — miss it, wait for the next one"),
                       ("mirrors", "MIRRORS — where this country shows up in someone else's data"),
                       ("derivations", "DERIVING NUMBERS FROM STATUTES"),
                       ("demandables", "DOCUMENTS THE COUNTERPARTY SUPPLIES ITSELF")):
        if p.get(key):
            print("\n%s" % title)
            for x in p[key]:
                print("  · %s" % x)
    if p.get("closed"):
        print("\nNOT OBTAINABLE BY ANYONE")
        for x in p["closed"]:
            print("  X %s" % x)
    return 0


GENERATED_MARK = "<!-- generated from data/playbooks/%s.json — DO NOT EDIT BY HAND -->"


def to_markdown(iso2):
    """Human-readable view of a pack. The sole source of truth is the pack itself."""
    p = load(iso2.upper() + ".json")
    L = [GENERATED_MARK % p["iso2"],
         "# VERIFICATION ROUTE — %s (%s)" % (p.get("name", p["iso2"]), p["iso2"]),
         "> This file is **generated** from `data/playbooks/%s.json`. Make edits in the pack," % p["iso2"],
         "> then run `python tools/playbook.py --build-md`. Manual edits here are wiped out.",
         "",
         "**Pack verified:** %s" % p["verified"]]
    if p.get("note"):
        L += ["", p["note"]]
    if p.get("identity_rules"):
        L += ["", "## Identity cross-check — before querying sources", ""]
        L += ["- %s" % r for r in p["identity_rules"]]
    L += ["", "---", "", "## Route", ""]
    for s in sorted(p["steps"], key=lambda x: x.get("order", 999)):
        L += ["### Step `%s` — %s" % (s["id"], s["source"]), "",
              "| | |", "|---|---|",
              "| axis | `%s` |" % s["axis"],
              "| actor | %s |" % ACTORS[s["actor"]],
              "| access | %s · %s |" % (AUTH[s["auth"]], GEO[s["geo"]]),
              "| cost | %s |" % s["cost"],
              "| yields | %s |" % " · ".join(s["yields"])]
        if s.get("control"):
            L.append("| **control** | %s |" % s["control"])
        elif s.get("control_plan"):
            L.append("| ⛔ **control NOT IN PLACE — plan** | %s |" % s["control_plan"])
        L += ["| ⛔ an empty result does NOT mean | %s |" % s["null_means"], ""]
        for t in s.get("traps", []):
            L.append("⚠️ **Trap.** %s" % t)
        if s.get("traps"):
            L.append("")
        if s.get("legal_basis"):
            L += ["Legal basis for access: %s" % s["legal_basis"], ""]
    for key, title in (("verify_endpoints", "Authenticity verification and cross-checks"),
                       ("windows", "Seasonal windows — miss it, wait for the next one"),
                       ("mirrors", "Mirrors — where this country shows up in someone else's data"),
                       ("derivations", "Deriving numbers from statutes"),
                       ("demandables", "Documents the counterparty supplies itself")):
        if p.get(key):
            L += ["## %s" % title, ""] + ["- %s" % x for x in p[key]] + [""]
    if p.get("closed"):
        L += ["## Not obtainable by anyone", ""] + ["- ⛔ %s" % x for x in p["closed"]] + [""]
    if p.get("global_steps"):
        L += ["## Mandatory steps from the shared pack", "",
              "Run alongside the country's own steps. Definitions — `data/playbooks/ZZ.json`.",
              "", "| Step | Why in this country |", "|---|---|"]
        L += ["| `%s` | %s |" % (x["id"], x["why"]) for x in p["global_steps"]] + [""]
    return "\n".join(L)


def cmd_build_md():
    """Generates jurisdictions/<ISO2>.md from packs and removes files without a pack."""
    algo = os.path.join(BASE, "jurisdictions")
    if not os.path.isdir(algo):
        os.makedirs(algo)
    have = {f[:-5] for f in packs()}  # ZZ (shared pack) is generated alongside countries
    written, removed = [], []
    for iso in sorted(have):
        with open(os.path.join(algo, iso + ".md"), "w", encoding="utf-8") as fh:
            fh.write(to_markdown(iso))
        written.append(iso)
    for f in sorted(os.listdir(algo)):
        if f.endswith(".md") and f[:-3] not in have:
            os.remove(os.path.join(algo, f))
            removed.append(f[:-3])
    print("Generated from packs: %d — %s" % (len(written), ", ".join(written)))
    if removed:
        print("Removed files without a pack: %d" % len(removed))
        print("  " + ", ".join(removed))
        print("\nThis is not a loss: these countries never had a route, only a skeleton")
        print("from the availability matrix. The capability declaration for them lives")
        print("in `python tools/coverage.py <ISO2>` and hasn't gone anywhere.")
    return 0


def controls(iso2):
    p = load(iso2.upper() + ".json")
    print("CONTROL CHECKPOINTS — %s. Run regularly: a silent control means" % p["iso2"])
    print("the source broke, and you need to know that before the client does.\n")
    n = 0
    for s in p["steps"]:
        if s.get("control"):
            print("  %-24s %s" % (s["id"], s["control"])); n += 1
    print("\ntotal controls: %d" % n)
    return 0


def cmd_check():
    fs = packs()
    problems = []
    for f in fs:
        problems.extend(validate(f))
    print("Packs: %d" % len(fs))
    steps = sum(len(load(f).get("steps", [])) for f in fs)
    allsteps = [s for f in fs for s in load(f).get("steps", [])]
    ctl = sum(1 for s in allsteps if s.get("control"))
    plan = sum(1 for s in allsteps if not s.get("control") and s.get("control_plan"))
    print("Steps: %d, with a control checkpoint: %d" % (steps, ctl))
    print("Without control but with a control plan: %d (product never once obtained)" % plan)
    if problems:
        print("\nCOMPLAINTS: %d" % len(problems))
        for x in problems:
            print("  - " + x)
        return 1
    print("\nFormat is fine.")
    return 0


def cmd_coverage():
    """The denominator is the jurisdiction matrix. The jurisdictions/ folder is
    generated from packs and cannot serve as the denominator: it always equals
    the number of packs."""
    import csv
    have = {f[:-5] for f in packs()} - {"ZZ"}  # the shared pack is not a country
    reg = os.path.join(BASE, "data", "jurisdictions.csv")
    all_ = set()
    if os.path.exists(reg):
        with open(reg, encoding="utf-8", newline="") as fh:
            all_ = {r["iso2"].strip().upper() for r in csv.DictReader(fh, delimiter=";")}
    print("ROUTE EXISTS: %d of %d countries in the matrix" % (len(have), len(all_)))
    print("  " + ", ".join(sorted(have)))
    if "ZZ.json" in packs():
        print("\nPlus the shared pack ZZ: works in any country (sanctions, documents, domain).")
    missing = sorted(all_ - have)
    if missing:
        print("\n⛔ NO ROUTE — NOT USABLE: %d" % len(missing))
        print("  Only a capability declaration exists for them: tools/coverage.py <ISO2>")
        print("  " + ", ".join(missing))
    return 0


def cmd_stale(today, days=180):
    out = []
    for f in packs():
        p = load(f)
        if p.get("verified", "") < (
            _dt.date(*[int(x) for x in today.split("-")]) - _dt.timedelta(days=days)
        ).isoformat():
            out.append((p["verified"], p["iso2"]))
    if not out:
        print("As of %s there are no overdue packs (threshold %d days)." % (today, days))
        return 0
    print("DUE FOR RE-VERIFICATION as of %s:" % today)
    for d, i in sorted(out):
        print("  [%s] %s" % (d, i))
    return 0


# ⛔ The broken fixture deliberately carries an unknown actor: this checks that
# the field-level checks actually fire.
BROKEN = {"iso2": "XX", "verified": "2026-01-01", "steps": [
    {"id": "x", "axis": "a1_identity", "source": "s", "actor": "nonexistent",
     "auth": "none", "geo": "ok", "cost": "0", "yields": ["a"], "kind": "search"}]}


# ⛔ The good fixture must carry EVERYTHING the current checks require, including
# checks added after it. Without it, the validator's self-check is always red.
GOOD = {"iso2": "YY", "verified": "2026-01-01", "steps": [
    {"id": "y", "axis": "a1_identity", "source": "s", "actor": "auto", "auth": "none",
     "geo": "ok", "cost": "0", "yields": ["a"], "kind": "search",
     "control": "a known-present checkpoint", "null_means": "the source does not cover X"}]}


def cmd_selftest():
    import tempfile
    global PACKS
    real = PACKS
    tmp = tempfile.mkdtemp(prefix="pbcheck")
    try:
        PACKS = tmp
        json.dump(BROKEN, open(os.path.join(tmp, "XX.json"), "w", encoding="utf-8"))
        json.dump(GOOD, open(os.path.join(tmp, "YY.json"), "w", encoding="utf-8"))
        bad, good = validate("XX.json"), validate("YY.json")
    finally:
        PACKS = real
    print("Broken pack — complaints: %d" % len(bad))
    for x in bad:
        print("   - " + x)
    print("Valid pack — complaints: %d" % len(good))
    ok = True
    if len(bad) < 3:
        print("\nTHE VALIDATOR ITSELF IS BROKEN: the broken pack passed with almost no complaints."); ok = False
    if good:
        print("\nTHE VALIDATOR ITSELF IS BROKEN: the valid pack was rejected."); ok = False
    if not ok:
        return 2
    print("\nThe validator catches broken packs and passes valid ones.")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Jurisdiction algorithm base")
    ap.add_argument("--algo", metavar="ISO2")
    ap.add_argument("--controls", metavar="ISO2")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--coverage", action="store_true")
    ap.add_argument("--stale", action="store_true")
    ap.add_argument("--build-md", action="store_true", dest="build_md")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--today", default=_dt.date.today().isoformat())
    a = ap.parse_args()
    if a.selftest:
        return cmd_selftest()
    if a.build_md:
        return cmd_build_md()
    if a.algo:
        return render(a.algo)
    if a.controls:
        return controls(a.controls)
    if a.coverage:
        return cmd_coverage()
    if a.stale:
        return cmd_stale(a.today)
    return cmd_check()


if __name__ == "__main__":
    sys.exit(main())
