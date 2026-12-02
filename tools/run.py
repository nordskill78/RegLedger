# -*- coding: utf-8 -*-
"""Run file: creates, checks, and turns into a report skeleton.

The tool's purpose in one line: **the report is backed by the log, not the output**.
The run file records which algorithm version was used, how each step ended,
and whether a positive control was run wherever the result set was empty.

Usage:
    python tools/run.py --new --id 2026-014 --jur Turkey --tier full
    python tools/run.py --check runs/2026-014/run.md
    python tools/run.py --report TR            report skeleton by availability matrix
    python tools/run.py --selftest             positive control for the tool
"""
import argparse
import hashlib
import io
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKS = os.path.join(BASE, "data", "playbooks")
RUNS = os.path.join(BASE, "runs")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Step statuses. Order matters: what needs control comes first.
STATUSES = {
    "DONE_FOUND": "source responded, a match was found",
    "DONE_EMPTY": "source responded, no matches — REQUIRES CONTROL",
    "SOURCE_UNAVAILABLE": "captcha, login wall, block, timeout, blank page on HTTP 200",
    "SOURCE_CHANGED": "address moved, or the search behaves differently than in the algorithm",
    "NOT_DONE": "step was not performed — a run defect, not a property of the jurisdiction",
    "NOT_APPLICABLE": "step does not apply to this entity or tier",
}
NEEDS_CONTROL = ("DONE_EMPTY",)
NEEDS_REASON = ("SOURCE_UNAVAILABLE", "SOURCE_CHANGED", "NOT_DONE", "NOT_APPLICABLE")

# An admission that no control was run is NOT a control. Caught on the very first
# run of the gate on 2026-08-12: the "⛔ MISSING" field was counted as filled in,
# and the run file closed as correct even though the control had not passed.
NOT_A_CONTROL = re.compile(
    r"missing|not\s+run|not\s+conducted|no\s+control|not\s+done|"
    r"^run\b|"          # unfilled placeholder from the pack — not a result
    r"⛔|^[-—–]+$|^n/?a$|^no$|^—\s*$", re.I)


def control_is_real(text):
    """A control means a description of an actual run, not a note that one is missing."""
    t = (text or "").strip()
    if not t:
        return False
    return not NOT_A_CONTROL.search(t)

# Step status -> fact status in the report. The mapping is one-directional.
TO_FACT = {
    "DONE_FOUND": "FOUND",
    "DONE_EMPTY": "NO MATCHES",
    "SOURCE_UNAVAILABLE": "NOT OBTAINED",
    "SOURCE_CHANGED": "NOT OBTAINED",
    "NOT_DONE": "NOT OBTAINED",
    "NOT_APPLICABLE": "NOT CHECKED",
}

# Why a report block is closed. A generic "unavailable" wording is forbidden:
# the reader must understand WHAT exactly is blocking it and WHAT to do instead.
BLOCK_REASON = {
    "T2": ("AVAILABLE FOR A FEE, NOT INCLUDED IN THIS RUN",
           "obtain it as a separate step — the source's own fee applies"),
    "T3": ("CANNOT BE OBTAINED REMOTELY — LOCAL AGENT ONLY",
           "order a local agent's visit, or require the document from the counterparty"),
    "T4": ("NOT PUBLISHED IN THIS JURISDICTION TO ANYONE",
           "the document exists only with the counterparty itself — require it in the contract"),
}


def algo_path(code):
    return os.path.join(PACKS, "%s.json" % code.upper())


def algo_version(code):
    """Pack fingerprint: a year from now, answers which route we worked with."""
    p = algo_path(code)
    if not os.path.exists(p):
        return None, None
    raw = io.open(p, "rb").read()
    return hashlib.sha256(raw).hexdigest()[:8], len(raw)


def algo_steps(code):
    """Steps are taken from the pack — the single source of the route.

    The run file cannot drift from the method, because the method is the same file.
    Each step arrives with its control entity and the "what zero does NOT mean"
    formula — the operator does not have to recall them.
    """
    import json
    p = algo_path(code)
    if not os.path.exists(p):
        return []
    pack = json.load(io.open(p, encoding="utf-8"))
    steps = sorted(pack.get("steps", []), key=lambda x: x.get("order", 999))
    glob = os.path.join(PACKS, "ZZ.json")  # shared pack; the former _GLOBAL was merged into ZZ on 2026-08-20
    if os.path.exists(glob):
        g = json.load(io.open(glob, encoding="utf-8"))
        steps += sorted(g.get("steps", []), key=lambda x: x.get("order", 999))
    return steps


def new_run(order_id, jur, tier, today):
    import jurisdiction as J
    code, why = J.resolve(jur)
    if not code:
        return None, "⛔ STOP. %s" % why
    steps = algo_steps(code)
    if not steps:
        return None, ("⛔ Jurisdiction %s has no route: pack data/playbooks/%s.json does not exist.\n"
                      "   This is not a minor gap — the toolkit cannot work this country yet.\n"
                      "   Only a capability declaration exists: python tools/coverage.py %s\n"
                      "   For the country to appear: a live source check with control ->\n"
                      "   pack -> python tools/playbook.py --check --build-md"
                      % (code, code, code))
    ver, size = algo_version(code)
    row = J.load_registry().get(code, {})
    ready = J.READINESS.get(row.get("status", ""), ("?", "?"))

    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", order_id or ""):
        return None, ("⛔ Run id must be 1-64 characters of letters, digits, '.', '_' or '-' "
                      "(got %r) — it names a directory under runs/" % order_id)
    d = os.path.join(RUNS, order_id)
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "run.md")
    if os.path.exists(path):
        return None, "⛔ Run file already exists: %s — overwrite is not allowed" % path

    L = ["# RUN FILE %s" % order_id,
         "> Created by `tools/run.py`. Protocol — `docs/RUN_PROTOCOL.md`.",
         "> ⛔ The report is not released until `python tools/run.py --check` passes.",
         "",
         "| | |", "|---|---|",
         "| Jurisdiction | **%s** (%s) — %s |" % (code, row.get("name_en", "?"), why),
         "| Readiness level | **%s** — %s |" % ready,
         "| Route | `data/playbooks/%s.json`, version **%s**, %d bytes |" % (code, ver, size),
         "| Run date | %s |" % today,
         "| Tier | %s |" % tier,
         "| Risk direction | FILL IN: client pays / client is paid |",
         "| Identity lock | FILL IN: name + registration number |",
         "",
         "**Line for the report header:** performed per algorithm `%s` "
         "version `%s` on %s." % (code, ver, today),
         "",
         "## Allowed step statuses",
         ""]
    for k, v in STATUSES.items():
        L.append("- `%s` — %s" % (k, v))
    L += ["",
          "⛔ `DONE_EMPTY` without a filled-in control is invalid: it is "
          "`SOURCE_UNAVAILABLE`, not an absence of information.",
          "", "---", "", "## Steps", ""]

    ACT = {"auto": "automatically", "operator": "OPERATOR — captcha, login, or rendering",
           "local": "LOCAL IN-COUNTRY AGENT", "subject": "provided by the counterparty itself"}
    for i, s in enumerate(steps, 1):
        L += ["### %d. `%s` — %s" % (i, s.get("id", "?"), s.get("source", "?")),
              "",
              "> axis `%s` · operator: **%s** · cost: %s"
              % (s.get("axis", "?"), ACT.get(s.get("actor"), s.get("actor")), s.get("cost", "?")),
              "> ⛔ an empty result does NOT mean: %s" % s.get("null_means", "—"),
              ""]
        for t in s.get("traps", []):
            L.append("> ⚠️ %s" % t)
        if s.get("traps"):
            L.append("")
        L += ["- **Status:** NOT_DONE",
              "- **Source:** %s" % s.get("source", ""),
              "- **Date accessed:** ",
              "- **Queries:** ",
              "- **Control:** %s" % (
                  ("RUN: " + s["control"]) if s.get("control")
                  else "not required — not a search step"),
              "- **Artifact:** ",
              "- **Reason / next step:** ",
              ""]

    L += ["---", "",
          "## Run summary", "",
          "- Total steps: %d" % len(steps),
          "- Filled in by `--check` when the run file is closed.",
          ""]
    io.open(path, "w", encoding="utf-8").write("\n".join(L))
    return path, "Run file created: %s\nSteps: %d · algorithm %s version %s" % (
        path, len(steps), code, ver)


def parse_run(text):
    """-> list of steps, each with a dict of fields."""
    steps = []
    cur = None
    for line in text.splitlines():
        m = re.match(r"^###\s+\d+\.\s+(.*)$", line.strip())
        if m:
            cur = {"title": m.group(1).strip()}
            steps.append(cur)
            continue
        if cur is None:
            continue
        f = re.match(r"^-\s+\*\*(.+?):\*\*\s*(.*)$", line.strip())
        if f:
            cur[f.group(1).strip().lower()] = f.group(2).strip()
    return steps


def check(path):
    if not os.path.exists(path):
        return 1, "⛔ File not found: %s" % path
    steps = parse_run(io.open(path, encoding="utf-8").read())
    if not steps:
        return 1, "⛔ No steps found in the run file — the file is corrupted or the wrong one"

    bad, counts = [], {}
    for i, s in enumerate(steps, 1):
        st = s.get("status", "")
        counts[st] = counts.get(st, 0) + 1
        if st not in STATUSES:
            bad.append("step %d \"%s\": unknown status \"%s\"" % (i, s["title"][:40], st))
            continue
        if st in NEEDS_CONTROL and not control_is_real(s.get("control")):
            how = "field is empty" if not (s.get("control") or "").strip() \
                  else "the field notes the ABSENCE of a control, not its result"
            bad.append("step %d \"%s\": `%s` without a positive control (%s) — "
                       "this is SOURCE_UNAVAILABLE, not an absence of information"
                       % (i, s["title"][:40], st, how))
        if st in NEEDS_CONTROL and not s.get("source"):
            bad.append("step %d \"%s\": empty result with no source named"
                       % (i, s["title"][:40]))
        if st == "DONE_FOUND" and not s.get("artifact"):
            bad.append("step %d \"%s\": a finding with no artifact" % (i, s["title"][:40]))
        if st in NEEDS_REASON and not s.get("reason / next step"):
            bad.append("step %d \"%s\": `%s` without a reason and a next step"
                       % (i, s["title"][:40], st))

    out = ["RUN FILE CHECK: %s" % path, "=" * 72, ""]
    out.append("Steps: %d" % len(steps))
    for k in STATUSES:
        if counts.get(k):
            out.append("  %-22s %d  ->  report: %s" % (k, counts[k], TO_FACT[k]))
    unknown = [k for k in counts if k not in STATUSES]
    for k in unknown:
        out.append("  %-22s %d  ->  ⛔ status not in the dictionary" % (k or "(empty)", counts[k]))
    out.append("")
    if bad:
        out.append("⛔ RUN FILE NOT CLOSED — issues: %d" % len(bad))
        for b in bad:
            out.append("   - %s" % b)
        out.append("")
        out.append("The report for this run file must not be released.")
        return 1, "\n".join(out)
    if counts.get("NOT_DONE"):
        out.append("⚠️ Steps not done: %d. They go into the report as NOT OBTAINED "
                   "and are a run defect, not a property of the jurisdiction."
                   % counts["NOT_DONE"])
    out.append("✅ Run file closed correctly. The report may be released.")
    return 0, "\n".join(out)


def report_skeleton(code):
    """One template for everyone; the country only sets block availability."""
    import coverage as C
    import jurisdiction as J
    reg = J.load_registry()
    row = reg.get(code.upper())
    if not row:
        return ("Country %s is not in the registry. The procedure for resolving an "
                "unfamiliar jurisdiction is docs/COVERAGE_MODEL.md." % code.upper())
    ver, _ = algo_version(code)
    ready = J.READINESS.get(row["status"], ("?", "?"))
    L = ["REPORT SKELETON — %s (%s)" % (row["name_en"], row["iso2"]),
         "Algorithm version %s · readiness: %s" % (ver or "no file", ready[0]),
         "=" * 72, "",
         "Blocks 1-6 are always mandatory (REPORT_TEMPLATE §5).",
         "The 'What was checked' block is assembled from the run file: step status -> fact status.",
         ""]
    open_, closed = [], []
    for key, title, demand in C.AXES:
        tier = row[key]
        (open_ if tier in ("T0", "T1") else closed).append((title, tier, demand))

    L.append("INCLUDED IN THE REPORT AND COLLECTED BY US:")
    for t, tier, _ in open_:
        L.append("  + %-46s %s" % (t, tier))
    if not open_:
        L.append("  (no automated sources established for this country)")
    L.append("  + Sanctions and restrictive measures — works in any country")
    L.append("  + Forensics of submitted documents — works in any country")
    L.append("")
    L.append("'UNVERIFIED CRITICAL DEPENDENCIES' BLOCK — printed verbatim:")
    L.append("")
    for t, tier, demand in closed:
        why, act = BLOCK_REASON.get(tier, ("UNAVAILABLE", "clarify"))
        L.append("  %s" % t)
        L.append("    Status: %s" % why)
        L.append("    Your step: %s" % act)
        L.append("    Require from the counterparty: %s" % demand)
        L.append("")
    if row["a8_bank_account"] in ("T0", "T1"):
        L.append("*** The state publishes bank accounts: matching the invoice account")
        L.append("    against the official list gives a binary answer. State the request DATE.")
    else:
        L.append("*** Matching the account against a state registry is not possible. In the")
        L.append("    report as an unverifiable dependency + verbal confirmation of the details")
        L.append("    using the number from the registry, not from the letter.")
    L.append("")
    L.append("⛔ A caveat with no buyer action is forbidden (REPORT_TEMPLATE §6):")
    L.append("   every closed line carries a 'Your step'.")
    return "\n".join(L)


def selftest():
    """The check must catch a broken run file and pass a valid one."""
    fails = []
    good = """### 1. Step one
- **Status:** DONE_EMPTY
- **Source:** registry
- **Control:** known entity -> 221 records
- **Artifact:** snap1.pdf
### 2. Step two
- **Status:** DONE_FOUND
- **Source:** registry
- **Artifact:** snap2.pdf
"""
    bad_nocontrol = good.replace("- **Control:** known entity -> 221 records",
                                 "- **Control:** ")
    # An admission that no control was run must not pass as a control.
    bad_fakecontrol = good.replace("- **Control:** known entity -> 221 records",
                                   "- **Control:** ⛔ MISSING — was not run")
    bad_dash = good.replace("- **Control:** known entity -> 221 records",
                            "- **Control:** —")
    # An unfilled placeholder from the pack must not pass as a completed control.
    bad_todo = good.replace("- **Control:** known entity -> 221 records",
                            "- **Control:** RUN: any major entity in the country")
    bad_status = good.replace("DONE_FOUND", "VERIFIED")
    bad_noartifact = good.replace("- **Artifact:** snap2.pdf", "- **Artifact:** ")

    tmp = os.path.join(RUNS, "_selftest_run.md")
    def run(txt):
        os.makedirs(RUNS, exist_ok=True)
        io.open(tmp, "w", encoding="utf-8").write(txt)
        rc, _ = check(tmp)
        return rc

    if run(good) != 0:
        fails.append("a valid run file was rejected")
    if run(bad_nocontrol) == 0:
        fails.append("empty result without a control was accepted as absence of information")
    if run(bad_fakecontrol) == 0:
        fails.append("a 'control missing' note was counted as a control")
    if run(bad_dash) == 0:
        fails.append("a dash in the control field was counted as a control")
    if run(bad_todo) == 0:
        fails.append("an unfilled 'RUN:' placeholder was counted as a completed control")
    if run(bad_status) == 0:
        fails.append("a status outside the dictionary was accepted")
    if run(bad_noartifact) == 0:
        fails.append("a finding without an artifact was accepted")
    if os.path.exists(tmp):
        os.remove(tmp)

    if set(TO_FACT) != set(STATUSES):
        fails.append("the step-status-to-fact-status mapping is incomplete")

    if fails:
        print("SELFTEST FAILED — issues: %d" % len(fails))
        for f in fails:
            print("   - %s" % f)
        return 1
    print("Selftest passed: 8 controls.")
    print("The tool rejects an empty result without a control, a note that a control")
    print("is missing, a dash, an UNFILLED PACK PLACEHOLDER, a finding without an artifact,")
    print("and a status outside the dictionary; a valid run file passes.")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--new", action="store_true")
    ap.add_argument("--id")
    ap.add_argument("--jur", help="jurisdiction code or name")
    ap.add_argument("--tier", default="full")
    ap.add_argument("--today", default="")
    ap.add_argument("--check", metavar="PATH")
    ap.add_argument("--report", metavar="ISO2")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        return selftest()
    if a.check:
        rc, txt = check(a.check)
        print(txt)
        return rc
    if a.report:
        print(report_skeleton(a.report))
        return 0
    if a.new:
        if not (a.id and a.jur):
            print("Need --id and --jur")
            return 1
        if not a.today:
            print("⛔ Pass --today YYYY-MM-DD: the run date must be set explicitly, "
                  "otherwise the run file is not reproducible.")
            return 1
        path, msg = new_run(a.id, a.jur, a.tier, a.today)
        print(msg)
        return 0 if path else 1
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
