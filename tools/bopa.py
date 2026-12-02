# -*- coding: utf-8 -*-
"""Andorra Official Gazette (BOPA) — search and document retrieval.

The gazette's website is a browser-side application; search is performed by
a separate backend endpoint that accepts JSON. It is called directly here.

⛔ TRAP 1. Documents are served as UTF-16. Reading them as UTF-8 produces text
   that looks coherent but is entirely wrong. `fetch_doc` tries several
   encodings and checks the result against a recognizable word.
⛔ TRAP 2. The two search modes give DIFFERENT results: mode=2 is an exact
   phrase, mode=1 is separate words. On a distinctive part of a name, word
   mode returns hundreds of unrelated publications.
"""
import json
import os
import re
import sys
import urllib.request

# Reconfigured BEFORE anything else can print or exit: the sys.exit() below,
# for one, prints a message with an em dash, and on Windows a default
# console codepage mangles it into a replacement character unless the
# stream encoding is fixed first.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8")

# Endpoint URLs and their widget access codes are not committed to this
# repository — set them via environment variables. See docs for how to
# obtain a public widget key from the search page at bopa.ad.
ENDPOINT = os.environ.get("BOPA_ENDPOINT_URL")
FILTERS_URL = os.environ.get("BOPA_FILTERS_URL")

if not ENDPOINT or not FILTERS_URL:
    sys.exit("Set BOPA_ENDPOINT_URL and BOPA_FILTERS_URL — a public widget key "
              "from the search page at bopa.ad")

MODE_WORDS = 1   # separate words
MODE_PHRASE = 2  # exact phrase


_FILTERS = {}


def filters():
    """Directory of gazette sections: {'temes': {name: guid}, 'organismes': {...}}.

    ⛔ Without it, search CANNOT be restricted to a section — and restricting
    by section is exactly what gives a positive control on "how many
    publications exist in this genre in total".
    """
    if _FILTERS:
        return _FILTERS
    req = urllib.request.Request(FILTERS_URL,
                                 headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.loads(r.read().decode("utf-8"))
    for key, outer, inner in (("temes", "temes", "temes"),
                              ("organismes", "organismes", "organismes")):
        m = {}
        for grp in d.get(outer, []):
            for x in grp.get(inner, []):
                m[(x.get("name") or "").strip()] = x.get("guid")
            m[(grp.get("temaPare") or grp.get("organismePare") or "").strip()] = None
        _FILTERS[key] = m
    return _FILTERS


def _flt(value, kind):
    """Converts a section name or guid to the form the endpoint accepts.

    ⛔ TRAP, measured 2026-08-24: the endpoint accepts ONLY an array of the
    form [{"filterType": "eq", "filterValue": "<guid>"}]. Any non-empty
    STRING gives HTTP 400 — i.e. trying to restrict the search by section
    "by name" doesn't narrow the result set, it crashes the request.
    """
    if not value:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    guid = value
    if "-" not in value or len(value) != 36:
        guid = filters().get(kind, {}).get(value.strip())
        if not guid:
            raise ValueError("section \"%s\" not found in directory" % value)
    return [{"filterType": "eq", "filterValue": guid}]


def search(text, mode=MODE_PHRASE, size=50, skip=0, tema="", organisme="",
           any_=""):
    """Search the gazette archive. Returns (totalCount, [records]).

    tema / organisme accept a section name or a guid; an empty value means
    search the entire archive.
    """
    body = {
        "textSearch": text, "temaFilter": _flt(tema, "temes"), "dateFilter": "",
        "organismeFilter": _flt(organisme, "organismes"), "butlletiFilter": "",
        "anyFilter": any_,
        "size": size, "skip": skip, "orderBy": "", "searchMode": mode,
    }
    req = urllib.request.Request(
        ENDPOINT, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=90) as r:
        d = json.loads(r.read().decode("utf-8"))
    return d.get("totalCount", 0), d.get("paginatedDocuments", [])


def brief(rec):
    """Short summary line for a record: date · issue · section · title."""
    m = rec.get("document", {})
    from urllib.parse import unquote_plus
    sumari = unquote_plus(m.get("sumari") or "")
    sumari = re.sub(r"<[^>]+>", " ", sumari)
    sumari = re.sub(r"\s+", " ", sumari).strip()
    return "%s | %s/%s | %s > %s | %s" % (
        (m.get("dataPublicacioButlleti") or "")[:10],
        m.get("numButlleti"), m.get("anyButlleti"),
        m.get("organismePare"), m.get("organisme"), sumari[:160])


def fetch_doc(url, probe=None):
    """Fetch a gazette document, trying multiple encodings.

    probe — a word that must appear in the correctly decoded text
    (e.g. 'Andorra'). Without it, a wrong encoding goes undetected.
    """
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=90) as r:
        raw = r.read()
    probe = probe or "Andorra"
    best = None
    for enc in ("utf-16", "utf-16-le", "utf-16-be", "utf-8", "cp1252",
                "iso-8859-1"):
        try:
            t = raw.decode(enc)
        except Exception:
            continue
        if probe.lower() in t.lower():
            return enc, t
        if best is None:
            best = (enc, t)
    return (best if best else ("?", raw.decode("utf-8", "replace")))


def text_of(html):
    """Plain text of the publication."""
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    t = re.sub(r"(?is)<br\s*/?>", "\n", t)
    t = re.sub(r"(?is)</(p|div|tr|h\d)>", "\n", t)
    t = re.sub(r"(?is)</t[dh]>", " | ", t)
    t = re.sub(r"(?s)<[^>]+>", "", t)
    try:
        from html import unescape
        t = unescape(t)
    except Exception:
        pass
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


if __name__ == "__main__":
    if sys.argv[1] == "--sections":
        f = filters()
        for k in ("temes", "organismes"):
            print("\n== %s" % k)
            for name, guid in sorted(f[k].items()):
                if guid:
                    print("   %-46s %s" % (name[:46], guid))
        sys.exit(0)
    q = sys.argv[1]
    mode = int(sys.argv[2]) if len(sys.argv) > 2 else MODE_PHRASE
    tema = sys.argv[3] if len(sys.argv) > 3 else ""
    n, docs = search(q, mode=mode, tema=tema)
    print("TOTAL: %d   (\"%s\", mode %s)" % (n, q, mode))
    for rec in docs:
        print("  ", brief(rec))
