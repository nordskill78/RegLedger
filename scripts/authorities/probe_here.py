"""Open the website of every register from here with the project's robot name (honest User-Agent).
A connection failure is retried once, so a random drop is not recorded as "closed".
Classes: open | wall (bot protection) | http (other server error) | timeout | refused | dns | ssl | other.
Reads registers.json, writes probe_pt.json (the file name is historical: first run was from Portugal)."""
import json, re, socket, ssl, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
UA = "ProvenanceDiligence/1.0 (+https://provenancediligence.com)"
WALL = re.compile(r"just a moment|cf-chl|captcha|access denied|attention required|are you a robot|incapsula|perimeterx|akamai|request unsuccessful|bot detection|ddos-guard", re.I)
CTX_LAX = ssl._create_unverified_context()

def once(url, ctx=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    try:
        r = urllib.request.urlopen(req, timeout=20, context=ctx)
        body = r.read(200000).decode("utf-8", "ignore")
        return ("wall" if WALL.search(body[:20000]) and len(body) < 30000 else "open"), r.status
    except urllib.error.HTTPError as e:
        body = e.read(50000).decode("utf-8", "ignore") if e.fp else ""
        return ("wall" if e.code in (403, 429, 503) and (WALL.search(body) or e.code == 429) else "http"), e.code
    except urllib.error.URLError as e:
        r = e.reason
        if isinstance(r, socket.gaierror): return "dns", None
        if isinstance(r, ConnectionRefusedError): return "refused", None
        if isinstance(r, ssl.SSLError) or "CERTIFICATE" in str(r).upper() or "SSL" in str(r).upper(): return "ssl", None
        if isinstance(r, (TimeoutError, socket.timeout)) or "timed out" in str(r): return "timeout", None
        if isinstance(r, ConnectionResetError) or "reset" in str(r).lower(): return "reset", None
        return "other", str(r)[:80]
    except (TimeoutError, socket.timeout):
        return "timeout", None
    except ConnectionResetError:
        return "reset", None
    except Exception as e:
        return "other", str(e)[:80]

def probe(url):
    k, c = once(url)
    if k in ("timeout", "refused", "reset", "other"):
        k, c = once(url)
    if k == "ssl":                       # bad certificate is a separate class, but check whether the site is alive
        k2, c2 = once(url, CTX_LAX)
        return {"class": "ssl", "lax": k2, "code": c2}
    return {"class": k, "code": c}

regs = json.load(open("registers.json", encoding="utf-8"))
urls = sorted({r["site"].strip() for r in regs if r["site"]})
urls = [u if u.startswith("http") else "http://" + u for u in urls]
with ThreadPoolExecutor(24) as ex:
    res = dict(zip(urls, ex.map(probe, urls)))
json.dump(res, open("probe_pt.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
from collections import Counter
print(len(urls), "addresses;", Counter(v["class"] for v in res.values()).most_common())
