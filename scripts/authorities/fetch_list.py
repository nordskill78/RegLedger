"""Download the GLEIF Registration Authorities List (official registers of all countries).
The list is defined by the GLEIF reference data, not by our choice of countries,
so coverage is not narrowed by selection. Writes registers.json."""
import json, urllib.request
out, page = [], 1
while True:
    u = f"https://api.gleif.org/api/v1/registration-authorities?page%5Bsize%5D=200&page%5Bnumber%5D={page}"
    d = json.load(urllib.request.urlopen(u, timeout=60))
    for r in d["data"]:
        a = r["attributes"]
        out.append({"ra": a["code"], "name": a["internationalOrganizationName"] or a["localOrganizationName"],
                    "site": a["website"], "countries": sorted({j["countryCode"] for j in a["jurisdictions"]})})
    if page >= d["meta"]["pagination"]["lastPage"]:
        break
    page += 1
json.dump(out, open("registers.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(out), "registers;", sum(1 for r in out if r["site"]), "with website;",
      len({c for r in out for c in r["countries"]}), "countries")
