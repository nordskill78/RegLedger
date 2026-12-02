"""Registers that did not open from Portugal (connection failure, or 403/451 without bot-protection
signs) are re-tested from check-host.net nodes: in their own country (where a node exists) and at 7
locations worldwide. This separates "closed by country" from "dead for everybody".
Positive control: the Mid Devon licensing portal. Note: check-host counts a redirect (301/302) as success.
Reads registers.json and probe_pt.json, writes geo_check.json."""
import json, subprocess, time, sys
def get(u):
    out = subprocess.run(["curl", "-s", "-m", "30", "-H", "Accept: application/json", u], capture_output=True, text=True).stdout
    return json.loads(out)
nodes = get("https://check-host.net/nodes/hosts")["nodes"]
by_cc = {}
for n, v in nodes.items():
    by_cc.setdefault(v["location"][0].upper(), []).append(n)
SPREAD = []
for cc in ["GB", "US", "SG", "BR", "IN", "JP", "DE"]:
    if cc in by_cc: SPREAD.append(sorted(by_cc[cc])[0])
regs = json.load(open("registers.json", encoding="utf-8"))
pt = json.load(open("probe_pt.json", encoding="utf-8"))
cc_of = {}
for r in regs:
    if r["site"]:
        u = r["site"].strip(); u = u if u.startswith("http") else "http://" + u
        cc_of.setdefault(u, set()).update(r["countries"])
sus = [u for u, v in pt.items() if v["class"] in ("timeout", "refused", "reset", "other")
       or (v["class"] == "http" and v["code"] in (403, 451))]
sus.append("https://mddclicensing.middevon.gov.uk/PAforLalpacLIVE/1/LicensingActPremises/Search/350")
cc_of[sus[-1]] = {"GB"}
jobs = {}
for u in sus:
    local = [n for cc in sorted(cc_of.get(u, ())) for n in sorted(by_cc.get(cc, []))[:2]]
    sel = list(dict.fromkeys(local + SPREAD))
    q = "&".join(["host=" + u] + ["node=" + n for n in sel])
    try:
        jobs[u] = {"id": get("https://check-host.net/check-http?" + q)["request_id"], "local": local, "nodes": sel}
    except Exception as e:
        jobs[u] = {"error": str(e)[:80]}
    time.sleep(1.2)
time.sleep(45)
res = {}
for u, j in jobs.items():
    if "id" not in j:
        res[u] = j; continue
    for _ in range(3):
        r = get("https://check-host.net/check-result/" + j["id"])
        if all(v is not None for v in r.values()): break
        time.sleep(15)
    ok = {n.split(".")[0]: bool(v and v[0] and v[0][0] == 1) for n, v in r.items()}
    res[u] = {"countries": sorted(cc_of.get(u, ())), "here": pt.get(u, {"class": "control"}),
              "local": [n.split(".")[0] for n in j["local"]], "ok": ok,
              "raw": {n.split(".")[0]: (v[0][2:4] if v and v[0] else None) for n, v in r.items()}}
json.dump(res, open("geo_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(res), "checked")
