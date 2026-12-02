# -*- coding: utf-8 -*-
"""Jurisdiction recognition and per-country verification algorithm lookup.

Answers the question that comes FIRST in any order: "whose rules do we use to
check this entity." Until that is resolved, no verification is possible — the
register, identifier format, and the set of available axes differ by country.

Three rules hardcoded into this tool:
  1. The ENTITY's jurisdiction is determined only by a registry identifier or
     an official document. Name, domain, and phone are a hypothesis, not a
     signal.
  2. The bank account determines the PAYMENT's jurisdiction, not the entity's.
     A mismatch between the two jurisdictions is not an input error but a
     finding: it is surfaced as a separate line.
  3. A conflict between strong signals is a STOP. Jurisdiction is never
     chosen by a vote among weak signals.

Run:
    python tools/jurisdiction.py --recognize --id 91320582MA1WG32Y4C
    python tools/jurisdiction.py --recognize --vat PL5252445274 --iban DE89370400440532013000
    python tools/jurisdiction.py --algo CN            per-country route (from a pack)
    python tools/jurisdiction.py --card               readiness showcase
    python tools/jurisdiction.py --selftest           positive control

The route lives in data/playbooks/<ISO2>.json and is owned by tools/playbook.py.
This file only handles jurisdiction recognition and readiness display — there
is a single source of truth.
"""
import argparse
import io
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(BASE, "data", "jurisdictions.csv")
ALGO_DIR = os.path.join(BASE, "jurisdictions")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# --------------------------------------------------------------------------
# Signals and their weight. A strong signal decides; weak signals only narrow
# the field.
# --------------------------------------------------------------------------
STRONG, MEDIUM, WEAK = "STRONG", "MEDIUM", "WEAK"

# VAT payer number prefix -> ISO2. Mismatches between the VAT code and the
# country code exist and are a common cause of misrouting.
VAT_PREFIX = {
    "EL": "GR",   # Greece files VAT under EL
    "XI": "GB",   # Northern Ireland after the UK left the EU
    "CHE": "CH",  # Switzerland
}

# Legal form in the name. Almost always ambiguous — hence WEAK and always a
# list of candidates, never a single country.
LEGAL_FORMS = [
    (r"sp\.?\s*z\s*o\.?\s*o\.?", ["PL"]),
    (r"\bs\.?\s*a\.?\b", ["PL", "FR", "ES", "PT", "CH", "BE", "LU"]),
    (r"s\.?\s*r\.?\s*o\.?", ["CZ", "SK"]),
    (r"\ba\.?\s*s\.?\b", ["CZ", "SK", "TR"]),
    (r"a\.?\s*ş\.?", ["TR"]),
    (r"ltd\.?\s*şti\.?", ["TR"]),
    (r"\bgmbh\b", ["DE", "AT", "CH"]),
    (r"\bag\b", ["DE", "AT", "CH"]),
    (r"\bug\b", ["DE"]),
    (r"\bab\b", ["SE"]),
    (r"\bas\b", ["NO", "DK"]),
    (r"\boy\b", ["FI"]),
    (r"\bbv\b|b\.?\s*v\.?", ["NL"]),
    (r"\bnv\b|n\.?\s*v\.?", ["NL", "BE"]),
    (r"\bs\.?\s*r\.?\s*l\.?\b", ["IT", "RO", "ES"]),
    (r"\bs\.?\s*p\.?\s*a\.?\b", ["IT"]),
    (r"\bd\.?\s*o\.?\s*o\.?\b", ["HR", "SI", "RS", "BA"]),
    (r"\bkft\b", ["HU"]),
    (r"\bzrt\b|\bnyrt\b", ["HU"]),
    (r"\bood\b|\bеоод\b|\bоод\b", ["BG"]),
    (r"有限公司|股份有限公司", ["CN", "TW"]),
    (r"\bpte\.?\s*ltd", ["SG"]),
    (r"\bsdn\.?\s*bhd", ["MY"]),
    (r"\bllc\b|\binc\.?\b|\bcorp\.?\b", ["US"]),
    (r"\bplc\b", ["GB"]),
    (r"\bfzco\b|\bfze\b|\bllc\s*-?\s*fz\b", ["AE"]),
]

# Top-level domain and phone code — the weakest signals: both can be bought
# from any country in the world.
TLD = {
    "pl": "PL", "cz": "CZ", "sk": "SK", "de": "DE", "at": "AT", "es": "ES",
    "se": "SE", "ro": "RO", "cn": "CN", "tr": "TR", "hu": "HU", "it": "IT",
    "nl": "NL", "be": "BE", "fi": "FI", "no": "NO", "dk": "DK", "pt": "PT",
    "gr": "GR", "bg": "BG", "hr": "HR", "si": "SI", "lt": "LT", "lv": "LV",
    "ee": "EE", "ie": "IE", "ch": "CH", "ae": "AE", "sg": "SG", "my": "MY",
}
PHONE_CC = {
    "48": "PL", "420": "CZ", "421": "SK", "49": "DE", "43": "AT", "34": "ES",
    "46": "SE", "40": "RO", "86": "CN", "90": "TR", "36": "HU", "39": "IT",
    "31": "NL", "32": "BE", "358": "FI", "47": "NO", "45": "DK", "351": "PT",
    "30": "GR", "359": "BG", "44": "GB", "1": "US", "971": "AE", "65": "SG",
}


# --------------------------------------------------------------------------
# Country name — an ATTRIBUTE, not a key. The table below resolves a name to
# an ISO code, and an ambiguous name STOPS the run instead of silently
# picking one candidate. Reason: names get renamed and reused, codes don't.
# --------------------------------------------------------------------------
NAME_ALIASES = {
    "china": "CN", "prc": "CN",
    "turkey": "TR", "turkiye": "TR", "türkiye": "TR",
    "poland": "PL", "polska": "PL",
    "czechia": "CZ", "czech republic": "CZ",
    "eswatini": "SZ", "swaziland": "SZ",
    "north macedonia": "MK", "macedonia": "MK",
    "myanmar": "MM", "burma": "MM",
    "netherlands": "NL", "holland": "NL",
    "uae": "AE", "united arab emirates": "AE",
    "uk": "GB", "united kingdom": "GB", "great britain": "GB", "britain": "GB",
    "usa": "US", "united states": "US",
    "liechtenstein": "LI", "fürstentum liechtenstein": "LI",
    "hong kong": "HK",
    "taiwan": "TW",
    "viet nam": "VN", "vietnam": "VN", "việt nam": "VN",
}
# Names that cannot be resolved unambiguously: stop and ask the human.
AMBIGUOUS_NAMES = {
    "congo": ("CD", "CG"),
    "korea": ("KR", "KP"),
    "virgin islands": ("VG", "VI"),
    "guinea": ("GN", "GQ", "GW"),
    "samoa": ("WS", "AS"),
    "sudan": ("SD", "SS"),
    "ireland": ("IE", "GB"),          # Ireland vs. Northern Ireland
    "china (greater)": ("CN", "HK", "TW", "MO"),
}

# Jurisdiction readiness level. Only what has been verified live is ready for use.
READINESS = {
    "VERIFIED": ("VERIFIED LIVE", "ready for use as a verification"),
    "SOURCED":  ("SOURCED", "usable with the source cited; live control scheduled"),
    "PARTIAL":  ("PARTIAL", "usable for the axes verified live"),
    "ASSUMED":  ("PROFILED", "mapped from the legal-family profile; live verification pending"),
}


def resolve(token, registry=None):
    """Name or code -> (ISO2, explanation) or (None, reason for the stop)."""
    registry = registry if registry is not None else load_registry()
    t = (token or "").strip()
    if not t:
        return None, "empty query"
    up = t.upper()
    if len(up) == 2 and up in registry:
        return up, "jurisdiction code"
    low = t.lower()
    if low in AMBIGUOUS_NAMES:
        return None, ("name «%s» is ambiguous: %s. The key is the code, "
                      "the human makes the choice" % (t, ", ".join(AMBIGUOUS_NAMES[low])))
    if low in NAME_ALIASES:
        return NAME_ALIASES[low], "name resolved to a code via the alias table"
    hits = [c for c, r in registry.items()
            if low in (r["name_en"].strip().lower(), r["name_ru"].strip().lower())]
    if len(hits) == 1:
        return hits[0], "name matched an entry in the jurisdiction registry"
    if len(hits) > 1:
        return None, "name «%s» matches several codes: %s" % (t, ", ".join(hits))
    return None, ("name «%s» could not be resolved to a code. Add it to the "
                  "alias table or pass the code instead" % t)


def load_registry():
    import csv
    rows = {}
    if not os.path.exists(REGISTRY):
        return rows
    with io.open(REGISTRY, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            rows[r["iso2"].strip().upper()] = r
    return rows


def country_name(code, registry=None):
    registry = registry if registry is not None else load_registry()
    row = registry.get(code.upper())
    return row["name_en"] if row else code.upper()


# --------------------------------------------------------------------------
# Checksums. Only the ones for which we have a positive control on a real
# number. The list grows ONLY after a live check.
# --------------------------------------------------------------------------
def iban_valid(value):
    """ISO 13616: move the first four characters to the end, letters to
    numbers, remainder mod 97."""
    s = re.sub(r"\s+", "", (value or "")).upper()
    if not re.match(r"^[A-Z]{2}\d{2}[A-Z0-9]{10,30}$", s):
        return None
    moved = s[4:] + s[:4]
    digits = "".join(str(ord(c) - 55) if c.isalpha() else c for c in moved)
    try:
        return int(digits) % 97 == 1
    except ValueError:
        return None


# Vietnam's unified enterprise code = tax number. Contrary to what the VN
# pack recorded on 2026-08-20 ("no checksum"), it DOES have a check digit.
# Established live on 2026-08-21: weights 31·29·23·19·17·13·7·5·3 over the
# first nine digits, tenth = 10 - (sum mod 11).
# Positive control — in selftest(): for two real codes all ten possible
# values of the last digit were tried, and the registry recognizes exactly
# the two that the formula produces; the other eighteen do not exist.
VN_MST_WEIGHTS = (31, 29, 23, 19, 17, 13, 7, 5, 3)


def vn_mst_valid(value):
    """Vietnam's unified enterprise code: True/False, None if the format
    doesn't match.

    Also accepts a place-of-business code such as "0101243700-001": the
    ten-digit head is checked, the three-digit suffix is not part of the
    checksum.
    """
    s = re.sub(r"[\s.]", "", (value or ""))
    m = re.fullmatch(r"(\d{10})(?:-(\d{3}))?", s)
    if not m:
        return None
    head = m.group(1)
    total = sum(int(head[i]) * VN_MST_WEIGHTS[i] for i in range(9))
    return (10 - total % 11) == int(head[9])


# Seychelles IBC (international business company) numbers are issued
# sequentially, so the number DATES THE INCORPORATION. The table below was
# built on 2026-08-21 from a local copy of the offshore-company register:
# 16,690 Seychelles records with a number and a date. The median strictly
# increases year over year, and the interquartile bands of adjacent years
# DO NOT OVERLAP — hence year-level precision.
# WARNING: the dataset stops at 2015: numbers above the top boundary are not
# dated.
SC_IBC_MEDIAN = {
    1999: 4279, 2000: 5949, 2001: 7203, 2002: 9636, 2003: 12141,
    2004: 16028, 2005: 21281, 2006: 29412, 2007: 37048, 2008: 49759,
    2009: 62930, 2010: 76584, 2011: 93103, 2012: 108481, 2013: 125345,
    2014: 146549, 2015: 166971,
}


def sc_ibc_vintage(number):
    """Seychelles company number -> year of incorporation, or None if it
    cannot be dated."""
    s = re.sub(r"\D", "", str(number or ""))
    if not s:
        return None
    n = int(s)
    years = sorted(SC_IBC_MEDIAN)
    if n < SC_IBC_MEDIAN[years[0]] * 0.75 or n > SC_IBC_MEDIAN[years[-1]] * 1.06:
        return None
    best, dist = None, None
    for y in years:
        d = abs(n - SC_IBC_MEDIAN[y])
        if dist is None or d < dist:
            best, dist = y, d
    return best


# Turkey. The registration number is built as "0" + a ten-digit tax number +
# a five-digit sequence number (16 digits), and the tax number itself has ITS
# OWN check digit. Established on 2026-08-21 on three public entities (data
# verified by hand) that publish mandatory disclosure under Article 1524 of
# the Commercial Code.
def tr_vkn_valid(value):
    """Turkish tax number: True/False, None if it isn't ten digits."""
    s = re.sub(r"[\s.\-]", "", (value or ""))
    if not re.fullmatch(r"\d{10}", s):
        return None
    d = [int(c) for c in s]
    total = 0
    for i in range(9):
        t = (d[i] + (9 - i)) % 10
        total += t if t == 9 else (t * pow(2, 9 - i)) % 9
    return (10 - total % 10) % 10 == d[9]


def tr_mersis_split(value):
    """Turkish registration number -> (tax number, sequence number), or None.

    The number is often printed without a leading zero — both forms are
    accepted.
    """
    s = re.sub(r"[\s.\-]", "", (value or ""))
    if not re.fullmatch(r"\d{15,16}", s):
        return None
    s = s.zfill(16)
    if s[0] != "0":
        return None      # a sole trader's number starts with a personal ID, not zero
    return s[1:11], s[11:]


def uscc_valid(value):
    """China's unified social credit code — via the dedicated tool with its
    reference cases."""
    try:
        import uscc
    except ImportError:
        return None
    s = re.sub(r"\s+", "", (value or "")).upper()
    if len(s) != 18:
        return None
    try:
        ok, _ = uscc.verify(s)
    except Exception:
        return None
    return bool(ok)


# --------------------------------------------------------------------------
# Andorra: NRT tax registration number
# --------------------------------------------------------------------------
# Primary source for the structure — the OECD's summary of Andorran
# identifiers, citing Law 21/2014 of 16 October and the Tax Administration
# Regulation of 2015-02-11: LETTER + SIX DIGITS + CHECK LETTER.
#
# STOP: the check-letter formula is NOT PUBLISHED in open primary sources.
# So the check here is NOT a checksum but a shape-and-range parse: it rejects
# a foreign format and catches a mismatch between the series and the legal
# form, but it does not prove the number is genuine. Do not present it as a
# proof of existence.
# Taiwan. Unified Business Number (統一編號), 8 digits. Verification logic
# from the Fiscal Information Agency (財政資訊中心), effective April 2023:
# weights 1·2·1·2·1·2·4·1, a two-digit product is replaced by the sum of its
# digits, the total must be divisible by 5 (previously by 10); if the
# seventh digit is 7, total + 1 is also accepted. Live control on
# 2026-09-02: 22099131 (TSMC, 台灣積體電路製造) — sum 30. WARNING: divisibility
# by 5 passes every fifth number by chance: this is a medium signal, not a
# strong one.
TW_UBN_WEIGHTS = (1, 2, 1, 2, 1, 2, 4, 1)


def tw_ubn_valid(value):
    """Taiwan's Unified Business Number (統一編號): True/False, None if it
    isn't eight digits."""
    s = re.sub(r"[\s\-]", "", (value or ""))
    if not re.fullmatch(r"\d{8}", s):
        return None
    total = 0
    for i, ch in enumerate(s):
        p = int(ch) * TW_UBN_WEIGHTS[i]
        total += p // 10 + p % 10
    if total % 5 == 0:
        return True
    return s[6] == "7" and (total + 1) % 5 == 0


# South Korea. Business registration number (사업자등록번호), 10 digits written
# as XXX-XX-XXXXX: weights 1·3·7·1·3·7·1·3·5 over the first nine, plus the
# integer part of (ninth digit × 5) / 10, check digit = (10 - sum mod 10) mod
# 10. Live control on 2026-09-02: 124-81-00998 (Samsung Electronics,
# 삼성전자) -> 8. No official publication of the formula was found from the
# NTS — the weights are confirmed only by the live-number control.
KR_BRN_WEIGHTS = (1, 3, 7, 1, 3, 7, 1, 3, 5)


def kr_brn_valid(value):
    """Korean business registration number (사업자등록번호): True/False, None if
    it isn't ten digits."""
    s = re.sub(r"[\s\-]", "", (value or ""))
    if not re.fullmatch(r"\d{10}", s):
        return None
    d = [int(c) for c in s]
    total = sum(d[i] * KR_BRN_WEIGHTS[i] for i in range(9)) + (d[8] * 5) // 10
    return (10 - total % 10) % 10 == d[9]


# Korea's corporate registration number (법인등록번호), 13 digits written as
# XXXXXX-XXXXXXX: 4 (registering authority) + 2 (entity type) + 6 (sequence)
# + 1. STOP: the check digit was ABOLISHED as of 2025-01-31 (Supreme Court
# Rule 대법원규칙 No. 3173): for new numbers the last digit is just part of
# the sequence. So the sum is only a corroborating signal for numbers issued
# before that date, and never a disqualifying one. Computed here under the
# OLD rule: weights 1·2·1·2… over 12 digits, check = (10 - sum mod 10) mod
# 10.
def kr_crn_legacy_check(value):
    """법인등록번호 (corporate registration number): True/False under the OLD
    rule; None if it isn't 13 digits."""
    s = re.sub(r"[\s\-]", "", (value or ""))
    if not re.fullmatch(r"\d{13}", s):
        return None
    d = [int(c) for c in s]
    total = sum(d[i] * (1 if i % 2 == 0 else 2) for i in range(12))
    return (10 - total % 10) % 10 == d[12]


AD_NRT_SERIES = {
    "F": ("individual, resident", (0, 699999)),
    "E": ("non-resident — individual or legal entity", (0, 999999)),
    "A": ("joint-stock company (societat anònima)", (700000, 799999)),
    "L": ("limited liability company (societat limitada)",
          (700000, 799999)),
    "C": ("pooled assets (comunitat de béns)", (0, 999999)),
    "D": ("public authority or institution", (0, 999999)),
    "G": ("tax group", (0, 999999)),
    "O": ("collective investment scheme", (0, 999999)),
    "P": ("association or foundation", (0, 999999)),
    "U": ("parapublic entity", (0, 999999)),
}


def ad_nrt_parse(value):
    """Parses an Andorran NRT. Returns (series, number, check letter,
    entity-type label, range_matches), or None if this isn't an NRT."""
    s = re.sub(r"[\s]", "", (value or "")).upper()
    m = re.fullmatch(r"([A-Z])-?(\d{6})-?([A-Z])", s)
    if not m:
        return None
    series, digits, check = m.group(1), m.group(2), m.group(3)
    if series not in AD_NRT_SERIES:
        return None
    label, (lo, hi) = AD_NRT_SERIES[series]
    n = int(digits)
    return series, n, check, label, (lo <= n <= hi)


# --------------------------------------------------------------------------
# Signal collection
# --------------------------------------------------------------------------
def collect(id_=None, vat=None, iban=None, name=None, address=None,
            domain=None, phone=None, swift=None, registry=None):
    registry = registry if registry is not None else load_registry()
    ev = []          # signals for the ENTITY's jurisdiction
    payment = None   # PAYMENT jurisdiction — a separate entity

    if id_:
        raw = re.sub(r"\s+", "", id_).upper()
        parsed_ad = ad_nrt_parse(raw)
        if parsed_ad:
            series, n, check, label, in_range = parsed_ad
            if in_range:
                ev.append((STRONG, "AD",
                           "Andorran tax registration number (NRT): series «%s» — "
                           "%s, the numeric part %06d falls within the range "
                           "reserved for this series, check letter «%s»"
                           % (series, label, n, check)))
            else:
                ev.append((MEDIUM, "AD",
                           "shape of an Andorran tax registration number (NRT), but "
                           "the numeric part %06d is OUTSIDE the range reserved "
                           "for series «%s» (%s)" % (n, series, label)))
        elif uscc_valid(raw):
            ev.append((STRONG, "CN", "China's unified social credit code, "
                                     "checksum matches: %s" % raw))
        elif re.match(r"^[0-9A-Z]{18}$", raw) and re.search(r"[A-Z]", raw):
            ev.append((MEDIUM, "CN", "shape of China's unified code (18 characters), "
                                     "but the CHECKSUM DOES NOT MATCH: %s" % raw))
        elif re.fullmatch(r"\d{3}-\d{2}-\d{5}", raw):
            # The XXX-XX-XXXXX pattern is a Korean business registration
            # number (사업자등록번호): the shape is distinctive, and we verify
            # the check digit.
            if kr_brn_valid(raw):
                ev.append((STRONG, "KR", "Republic of Korea business registration "
                                         "number (사업자등록번호) %s: the 3-2-5 pattern and "
                                         "the check digit match" % raw))
            else:
                ev.append((MEDIUM, "KR", "3-2-5 pattern of a Korean business "
                                         "registration number, but the CHECK DIGIT "
                                         "DOES NOT MATCH: %s" % raw))
        elif re.fullmatch(r"\d{6}-\d{7}|\d{13}", raw):
            # Korea's corporate registration number (법인등록번호). The check
            # digit was abolished as of 2025-01-31 — the sum corroborates but
            # does not disqualify.
            legacy = kr_crn_legacy_check(raw)
            ev.append((MEDIUM, "KR", "shape of a Korean corporate registration "
                                     "number (법인등록번호, 13 digits): %s — check digit "
                                     "under the old rule %s; abolished as of "
                                     "2025-01-31, so it no longer disqualifies "
                                     "the number"
                       % (raw, "matches" if legacy else "does not match")))
        elif re.fullmatch(r"\d{8}", raw):
            # Eight digits is a shape shared by three countries: Taiwan's
            # Unified Business Number (統一編號; checksum is divisibility by
            # 5, live control on 2026-09-02 on 22099131), Hong Kong's Business
            # Registration Number (BRN — primary key since 2023-12-27, no
            # checksum), and the Netherlands' Chamber of Commerce number (KvK,
            # no checksum). Divisibility by 5 passes every fifth number by
            # chance, so the Taiwan signal is only medium too.
            if tw_ubn_valid(raw):
                ev.append((MEDIUM, "TW", "eight digits, Taiwan's Unified Business "
                                         "Number (統一編號) checksum matches: "
                                         "%s — every fifth number passes it by "
                                         "chance, the country needs a second "
                                         "signal to confirm" % raw))
            ev.append((WEAK, "HK", "shape of a Hong Kong Business Registration "
                                   "Number (BRN, 8 digits): %s — no checksum" % raw))
            ev.append((WEAK, "NL", "shape of a Netherlands Chamber of Commerce "
                                   "number (KvK, 8 digits): %s — does not prove the "
                                   "country on its own" % raw))
        elif tr_mersis_split(raw) and tr_vkn_valid(tr_mersis_split(raw)[0]):
            vkn, serial = tr_mersis_split(raw)
            ev.append((STRONG, "TR", "Turkish registration number: split into "
                                     "«0 + tax number %s + sequence "
                                     "number %s», and the check digit of the "
                                     "tax number matches" % (vkn, serial)))
        elif re.fullmatch(r"9909\d{6}", raw):
            # TRAP THAT COST TIME on 2026-08-30 (reference case).
            # A foreign organization's Russian tax number (INN) has the
            # prefix 9909 and ten digits — and happens to pass the Turkish
            # checksum: e.g. 9909XXXXXX was recognized as a "Turkish tax
            # number." Routing sent the case to the wrong country.
            # => The 9909 prefix is parsed BEFORE the generic ten-digit branch.
            ev.append((STRONG, "RU",
                       "tax number (INN) of a FOREIGN organization registered "
                       "in Russia: prefix 9909 (%s). This is NOT a Turkish tax "
                       "number, even though the Turkish checksum matches on it"
                       % raw))
            ev.append((WEAK, None,
                       "STOP: this number does NOT determine the country of the "
                       "entity ITSELF: 9909 only indicates Russian tax "
                       "registration of a foreigner. Take the country from the "
                       "legal form in the name (Pte. Ltd. -> SG, GmbH -> DE, "
                       "B.V. -> NL) or from the Russian tax authority's register "
                       "of foreign organizations (EGRN) by the KIO code — the "
                       "last four digits of the INN"))
        elif re.fullmatch(r"\d{10}", raw):
            # STOP: ten digits is a shape shared by Vietnam and Turkey, and
            # their formulas are DIFFERENT. Measured on 2026-08-21: both pass
            # for roughly 0.9% of ten-digit numbers, and one of three live
            # Turkish numbers (7740290920) also passes the Vietnamese one. So
            # on a double match no choice is made — both signals are raised,
            # and the verdict stays undetermined.
            vn_ok, tr_ok = vn_mst_valid(raw), tr_vkn_valid(raw)
            if vn_ok and tr_ok:
                ev.append((MEDIUM, "VN", "ten digits: the VIETNAMESE code's "
                                         "check digit matches: %s" % raw))
                ev.append((MEDIUM, "TR", "the same ten digits: the TURKISH tax "
                                         "number's check digit also matches — "
                                         "the formulas differ, the number fits "
                                         "both" % ()))
            elif vn_ok:
                # Medium, not strong: a Vietnamese phone number passes the
                # sum with probability one in eleven. Measured on a live
                # example on 2026-08-21: phone 0906442254 passes the sum.
                ev.append((MEDIUM, "VN", "Vietnam's unified enterprise code, "
                                         "check digit matches: %s — that it belongs "
                                         "to this ENTITY's code is confirmed by the "
                                         "register, not by the formula" % raw))
            elif tr_ok:
                ev.append((MEDIUM, "TR", "Turkish tax number, check digit "
                                         "matches: %s" % raw))
            elif kr_brn_valid(raw):
                # Korean business registration number without dashes: the
                # check digit passes one in ten numbers by chance — a medium
                # signal, not a strong one.
                ev.append((MEDIUM, "KR", "ten digits without dashes: the check "
                                         "digit of a Korean business registration "
                                         "number (사업자등록번호) matches: %s — confirm "
                                         "the 3-2-5 pattern with a document" % raw))
            else:
                ev.append((WEAK, None, "ten digits (%s), but NEITHER the "
                                       "Vietnamese, NOR the Turkish, NOR the "
                                       "Korean check digit matches — a typo or a "
                                       "misread stamp impression" % raw))
        elif re.fullmatch(r"\d{12}", raw):
            ev.append((WEAK, "NL", "shape of a Netherlands place-of-business "
                                   "number (vestigingsnummer, 12 digits): %s" % raw))
        else:
            ev.append((WEAK, None, "identifier %s does not match any "
                                   "verifiable format" % raw))

    if vat:
        raw = re.sub(r"[\s\-\.]", "", vat).upper()
        m = re.match(r"^(CHE|[A-Z]{2})", raw)
        if m:
            pre = m.group(1)
            code = VAT_PREFIX.get(pre, pre)
            if code in registry or code in ("GB", "CH", "GR"):
                ev.append((STRONG, code,
                           "VAT number prefix «%s» -> %s" % (pre, code)))
            else:
                ev.append((WEAK, None, "VAT prefix «%s» is not mapped to a country" % pre))
        else:
            ev.append((WEAK, None, "VAT number without a letter prefix — "
                                   "the country cannot be determined from it"))

    if iban:
        raw = re.sub(r"\s+", "", iban).upper()
        ok = iban_valid(raw)
        if ok is True:
            payment = (raw[:2], "account checksum matches", raw)
        elif ok is False:
            payment = (raw[:2], "STOP: THE ACCOUNT CHECKSUM DOES NOT MATCH — "
                                "the detail is invalid or corrupted", raw)
        else:
            payment = (None, "string is not an account in IBAN format", raw)

    if name:
        low = name.lower()
        for pattern, codes in LEGAL_FORMS:
            if re.search(pattern, low):
                ev.append((WEAK, codes[0] if len(codes) == 1 else None,
                           "legal form in the name -> %s" % ", ".join(codes)))
                break

    if address:
        low = address.lower()
        # Netherlands postal code: four digits, a space, two letters. The
        # format is recognizable and nearly unique to the country, so the
        # signal is medium.
        if re.search("(?<![0-9])[0-9]{4} ?[A-Za-z]{2}(?![A-Za-z0-9])", address):
            ev.append((MEDIUM, "NL", "postal code in Netherlands format "
                                     "(4 digits + 2 letters) in the address"))
        for code, row in registry.items():
            names = [n.lower() for n in (row["name_en"], row["name_ru"]) if n.strip()]
            if any(nm in low for nm in names) or code.lower() in re.findall(r"\b[a-z]{2}\b", low):
                ev.append((MEDIUM, code, "country in the address: %s" % row["name_en"]))
                break

    if swift:
        sw = re.sub(r"[^A-Za-z0-9]", "", swift).upper()
        if re.fullmatch(r"[A-Z]{4}[A-Z]{2}[A-Z0-9]{2}([A-Z0-9]{3})?", sw):
            cc = sw[4:6]
            if cc in registry:
                ev.append((MEDIUM, cc, "country code in the SWIFT/BIC bank identifier: "
                                       "positions 5-6 give %s" % cc))
            else:
                ev.append((WEAK, None, "SWIFT country code %s is not in the reference list" % cc))
        else:
            ev.append((WEAK, None, "string %s does not match SWIFT format" % sw))

    if domain:
        tld = (domain or "").strip().lower().rstrip("/").split(".")[-1]
        if tld in TLD:
            ev.append((WEAK, TLD[tld], "top-level domain .%s" % tld))
        else:
            ev.append((WEAK, None, "top-level domain .%s does not indicate a country" % tld))

    if phone:
        digits = re.sub(r"[^\d]", "", phone)
        for length in (3, 2, 1):
            cc = digits[:length]
            if cc in PHONE_CC:
                ev.append((WEAK, PHONE_CC[cc], "phone code +%s" % cc))
                break

    return ev, payment


def decide(ev):
    """Verdict. A strong signal decides; a conflict of strong signals is a
    stop."""
    strong = sorted({c for lvl, c, _ in ev if lvl == STRONG and c})
    medium = sorted({c for lvl, c, _ in ev if lvl == MEDIUM and c})
    weak = sorted({c for lvl, c, _ in ev if lvl == WEAK and c})

    if len(strong) > 1:
        return "CONFLICT", strong
    if len(strong) == 1:
        return "RESOLVED", strong
    if len(medium) == 1 and not (set(weak) - set(medium)):
        return "HYPOTHESIS", medium
    if medium or weak:
        return "UNRESOLVED", sorted(set(medium) | set(weak))
    return "UNRESOLVED", []


def recognize(registry=None, **kw):
    registry = registry if registry is not None else load_registry()
    ev, payment = collect(registry=registry, **kw)
    verdict, codes = decide(ev)

    out = ["JURISDICTION ROUTING", "=" * 72, "", "Signals:"]
    if not ev:
        out.append("  (no input signal was provided)")
    for lvl, code, text in ev:
        out.append("  [%-8s] %-4s %s" % (lvl, code or "—", text))

    out.append("")
    out.append("VERDICT: %s%s" % (verdict, (" -> " + ", ".join(codes)) if codes else ""))

    if verdict == "RESOLVED":
        code = codes[0]
        row = registry.get(code)
        out.append("Entity jurisdiction: %s (%s)" % (country_name(code, registry), code))
        if row:
            out.append("Registry entry reliability: %s (checked %s)"
                       % (row["status"], row["checked"]))
            if row["status"] == "ASSUMED":
                out.append("!!! This entry has not been hand-verified. Run every step "
                           "of the algorithm with a positive control.")
        else:
            out.append("The country is not in the registry -> follow the unfamiliar-"
                       "jurisdiction resolution procedure, docs/COVERAGE_MODEL.md.")
        out.append("")
        out.append("NEXT PER THE PLAN:")
        out.append("  1. python tools/playbook.py --algo %s          route for this jurisdiction" % code)
        out.append("  2. python tools/coverage.py %s" % code)
        out.append("  3. python tools/playbook.py --controls %s      control subjects" % code)
        out.append("  4. python tools/run.py --new --id <order number> --jur %s "
                   "--today YYYY-MM-DD" % code)
    elif verdict == "CONFLICT":
        out.append("STOP. Strong signals point to different countries: %s"
                   % ", ".join(codes))
        out.append("   This is not an input error — it is a finding in its own right. "
                   "There may be two different entities, or a swapped detail.")
        out.append("   A human resolves this; the decision goes into the order log.")
    elif verdict == "HYPOTHESIS":
        out.append("Jurisdiction is PRESUMABLY %s, but there is no strong signal."
                   % ", ".join(codes))
        out.append("STOP: verification has NOT STARTED. A registry identifier or an "
                   "official document (extract, certificate of incorporation) is "
                   "required.")
    else:
        out.append("STOP. Jurisdiction is undetermined.")
        out.append("   Request a registry extract with a registration number from the "
                   "counterparty. Until then verification has not started.")

    out.append("")
    out.append("-" * 72)
    if payment:
        pcode, note, raw = payment
        out.append("PAYMENT JURISDICTION (account): %s — %s" % (pcode or "undetermined", note))
        if pcode and verdict == "RESOLVED" and pcode != codes[0]:
            out.append("WARNING: MISMATCH: entity in %s, account in %s." % (codes[0], pcode))
            out.append("  This is lawful on its own and common. But an explanation is "
                       "required BEFORE payment, and the account holder must match the "
                       "registered name.")
        elif pcode and verdict == "RESOLVED":
            out.append("Matches the entity's jurisdiction. This does NOT prove account "
                       "ownership — ownership is checked separately.")
    else:
        out.append("PAYMENT JURISDICTION: no account was provided. "
                   "Payment verification is a separate axis, and it has not been done "
                   "without an account.")
    return "\n".join(out)


# --------------------------------------------------------------------------
# Per-country algorithms
# --------------------------------------------------------------------------
AXES = [
    ("a1_identity", "Existence and identity"),
    ("a2_status", "Current registry status"),
    ("a3_owners", "Legal owners"),
    ("a3_ubo", "Ultimate beneficial owners"),
    ("a4_financials", "Financial statements"),
    ("a5_insolvency", "Insolvency and enforcement proceedings"),
    ("a6_litigation", "Litigation"),
    ("a8_bank_account", "Bank account ownership"),
    ("a9_licence", "Licences and regulated status"),
]
TIER_SHORT = {
    "T0": "open, machine-readable",
    "T1": "open, manual",
    "T2": "paid",
    "T3": "local operator only",
    "T4": "not obtainable by anyone",
}
STATUS_WARN = {
    "VERIFIED": "Sources were opened by us; positive control passed.",
    "SOURCED": "Confirmed by source; positive control has NOT been run. "
               "Run every step with a control.",
    "PARTIAL": "Part of the axes were verified. Unverified steps are flagged below.",
    "ASSUMED": "!!! NOT HAND-VERIFIED. This is not an algorithm but an estimate based "
               "on the legal-family type. No step is a fact until it is checked live.",
}


def card():
    """Coverage showcase: what is ready for use vs. what is an estimate.
    External readers only ever see the left-hand column."""
    registry = load_registry()
    by = {}
    for c, r in registry.items():
        by.setdefault(r["status"], []).append("%s %s" % (r["name_en"], c))
    out = ["COVERAGE SHOWCASE — %d jurisdictions in the database" % len(registry), "=" * 72, ""]
    for st in ("VERIFIED", "SOURCED", "PARTIAL", "ASSUMED"):
        if st not in by:
            continue
        title, note = READINESS[st]
        out.append("%s (%d) — %s" % (title, len(by[st]), note))
        out.append("  " + ", ".join(sorted(by[st])))
        out.append("")
    ver = len(by.get("VERIFIED", []))
    out.append("-" * 72)
    out.append("STOP: ONLY VERIFIED ROWS MAY BE CITED AS CHECKED CAPABILITY: %d, NOT %d."
               % (ver, len(registry)))
    out.append("   Having an algorithm file does not mean coverage: the estimate is built")
    out.append("   from the availability matrix and has not been verified live. Presenting")
    out.append("   an estimate as a verification is a false promise that misleads whoever")
    out.append("   relies on it. An unverified country is presented as \"jurisdiction")
    out.append("   resolution within X days\".")
    return "\n".join(out)


def show(code):
    """The route lives in the pack. This only displays it — there is a single
    source of truth."""
    code = code.upper()
    pack = os.path.join(BASE, "data", "playbooks", "%s.json" % code)
    path = os.path.join(ALGO_DIR, "%s.md" % code)
    if os.path.exists(pack) and os.path.exists(path):
        return io.open(path, encoding="utf-8").read()
    registry = load_registry()
    known = code in registry
    out = ["NO ROUTE FOR COUNTRY %s" % code, "=" * 72, ""]
    if known:
        row = registry[code]
        out += ["The country is in the matrix: %s, entry %s, checked %s."
                % (row["name_en"], row["status"], row["checked"]),
                "But **the matrix is a map, not a route**: it says what is obtainable",
                "in the country, and says nothing about how, by whom, at what cost, or",
                "with which point of contact. Cannot be treated as usable from the map",
                "alone.", ""]
    else:
        out += ["The country isn't in the matrix either. Unfamiliar-jurisdiction",
                "resolution procedure — docs/COVERAGE_MODEL.md.", ""]
    out += ["Available right now:",
            "  python tools/coverage.py %s        capability declaration" % code,
            "",
            "For the country to become usable:",
            "  1. live source verification with a positive control (docs/CONNECTOR_SPEC_TEMPLATE.md)",
            "  2. pack data/playbooks/%s.json" % code,
            "  3. python tools/playbook.py --check --build-md"]
    return "\n".join(out)


# --------------------------------------------------------------------------
# Positive control for the tool itself
# --------------------------------------------------------------------------
def selftest():
    """The control must catch broken cases and pass good ones — otherwise it
    is useless."""
    fails = []

    # 1. Account: canonical published IBAN examples must pass.
    for good in ("GB82WEST12345698765432", "DE89370400440532013000"):
        if iban_valid(good) is not True:
            fails.append("reference account %s rejected" % good)
    # 2. The same account with a changed digit must NOT pass.
    if iban_valid("DE89370400440532013001") is not False:
        fails.append("corrupted account accepted as valid")

    # 3. A strong signal decides.
    v, c = decide([(STRONG, "PL", ""), (WEAK, "DE", "")])
    if (v, c) != ("RESOLVED", ["PL"]):
        fails.append("weak signal outweighed a strong one")

    # 4. A conflict of strong signals must stop, not pick a majority.
    v, _ = decide([(STRONG, "PL", ""), (STRONG, "CZ", ""), (WEAK, "PL", "")])
    if v != "CONFLICT":
        fails.append("a conflict of strong signals did not stop routing")

    # 5. Weak signals alone do not yield a jurisdiction.
    v, _ = decide([(WEAK, "DE", ""), (WEAK, "DE", "")])
    if v != "UNRESOLVED":
        fails.append("a jurisdiction was assigned from weak signals alone")

    # 6. The VAT prefix is read correctly, including the non-standard Greek one.
    ev, _ = collect(vat="EL123456789")
    if not any(lvl == STRONG and code == "GR" for lvl, code, _ in ev):
        fails.append("VAT prefix EL was not mapped to Greece")

    # 7. China's unified social credit code: the reference case passes, a
    #    corrupted one does not.
    if uscc_valid("91320582MA1WG32Y4C") is not True:
        fails.append("reference China unified code rejected")
    if uscc_valid("91320582MA1WG32Y4D") is not False:
        fails.append("corrupted China unified code accepted")

    # 7g. Andorran tax registration number. Reference — a live public entity
    #     (verified by hand): series "L" must match the SLU legal form in the
    #     name, and the numeric part must fall in the legal-entity range.
    p = ad_nrt_parse("L-713437-V")
    if not p or p[0] != "L" or p[1] != 713437 or p[2] != "V" or not p[4]:
        fails.append("reference Andorran number L-713437-V parsed incorrectly")
    # A series outside the law's list is not an NRT at all.
    if ad_nrt_parse("Z-713437-V") is not None:
        fails.append("a non-existent Andorran series was accepted as an NRT")
    # A number outside the reserved range — shape valid, range not.
    p2 = ad_nrt_parse("L-123456-A")
    if not p2 or p2[4]:
        fails.append("an Andorran number outside the legal-entity range was accepted as matching")
    # Individual: own series and own range.
    p3 = ad_nrt_parse("F-123456-Z")
    if not p3 or not p3[4] or "individual" not in p3[3]:
        fails.append("the Andorran individual series was parsed incorrectly")
    # An unrelated format should not be recognized as Andorran.
    if ad_nrt_parse("91320582MA1WG32Y4C") is not None:
        fails.append("China's unified code was recognized as an Andorran number")
    ev_ad, _ = collect(id_="L-713437-V")
    if not any(lvl == STRONG and code == "AD" for lvl, code, _ in ev_ad):
        fails.append("the Andorran number did not produce a strong jurisdiction signal")

    # 7b. Vietnam's unified enterprise code. References — live public
    #     entities (verified by hand); rejection case — a code misread from a
    #     stamp impression on a scanned contract that gave zero in the register.
    for good in ("4201630496", "0111611621", "0100112437", "0100109106"):
        if vn_mst_valid(good) is not True:
            fails.append("reference Vietnam unified code %s rejected" % good)
    for bad in ("4201630498", "0011601685"):
        if vn_mst_valid(bad) is not False:
            fails.append("corrupted Vietnam unified code %s accepted" % bad)
    if vn_mst_valid("0100112437-001") is not True:
        fails.append("Vietnam place-of-business code with a suffix rejected")
    if vn_mst_valid("91320582MA1WG32Y4C") is not None:
        fails.append("an unrelated format was accepted as a Vietnam unified code")
    # Honest boundary: ten digits is not rare, and a phone number passes the sum.
    if vn_mst_valid("0906442254") is not True:
        fails.append("boundary control broken: the example no longer passes the sum")

    # 7c. Dating a Seychelles company by its number. References — real
    #     entries from the local dataset, each with a number and date of
    #     incorporation side by side.
    for num, year in (("003873", 1999), ("004067", 1999), ("021281", 2005),
                      ("076584", 2010), ("166971", 2015)):
        got = sc_ibc_vintage(num)
        if got != year:
            fails.append("Seychelles number %s dated %s instead of %d" % (num, got, year))
    # Honest boundary: past the top edge of the dataset, no date is given.
    for out in ("400000", "1", ""):
        if sc_ibc_vintage(out) is not None:
            fails.append("Seychelles number %r dated beyond the table's coverage" % out)

    # 7d. Turkey: tax-number check digit and registration-number assembly.
    #     References — a case entity and two companies with mandatory disclosure.
    for mersis, vkn in (("0196072196600018", "1960721966"),
                        ("774029092000001", "7740290920"),
                        ("0395082896300014", "3950828963")):
        if tr_vkn_valid(vkn) is not True:
            fails.append("reference Turkish tax number %s rejected" % vkn)
        got = tr_mersis_split(mersis)
        if not got or got[0] != vkn:
            fails.append("Turkish registration number %s did not split into %s" % (mersis, vkn))
    for bad in ("1960721967", "7740290921", "3950828964"):
        if tr_vkn_valid(bad) is not False:
            fails.append("corrupted Turkish tax number %s accepted" % bad)
    if tr_mersis_split("1234567890123456") is not None:
        fails.append("a Turkish sole-trader number was parsed as a company number")
    # STOP: ten digits is a shape shared by Vietnam and Turkey, and a live
    # Turkish number 7740290920 passes BOTH formulas. No choice may be made.
    v, codes = decide(collect(id_="7740290920")[0])
    if v != "UNRESOLVED" or codes != ["TR", "VN"]:
        fails.append("a number that fits both formulas was resolved to one country: %s %s"
                     % (v, codes))
    v, codes = decide(collect(id_="0395082896300014")[0])
    if (v, codes) != ("RESOLVED", ["TR"]):
        fails.append("the Turkish registration number did not resolve the jurisdiction")

    # 8. A mismatch between the entity's jurisdiction and the payment's must be surfaced.
    txt = recognize(id_="91320582MA1WG32Y4C", iban="DE89370400440532013000")
    if "MISMATCH" not in txt:
        fails.append("the mismatch between the entity's and the account's jurisdiction was not shown")

    # 9. A name resolves to a code, including after a country was renamed.
    for name, want in (("Turkey", "TR"), ("Türkiye", "TR"), ("China", "CN"),
                       ("Czech Republic", "CZ"), ("Swaziland", "SZ")):
        got, _ = resolve(name)
        if got != want:
            fails.append("name «%s» resolved to %s instead of %s" % (name, got, want))

    # 10. An ambiguous name STOPS the run rather than picking one country.
    for bad in ("Congo", "Korea", "Virgin Islands"):
        got, why = resolve(bad)
        if got is not None:
            fails.append("the ambiguous name «%s» was silently resolved to %s" % (bad, got))

    # 11. Taiwan: Unified Business Number. Reference — 22099131 (TSMC,
    #     台灣積體電路製造), live control on 2026-09-02 via the GCIS and GLEIF
    #     APIs. Eight digits is shared with HK and NL, so this number alone
    #     does NOT determine the jurisdiction — only a hypothesis alongside
    #     its neighbors.
    if tw_ubn_valid("22099131") is not True:
        fails.append("reference Taiwan Unified Business Number 22099131 rejected")
    if tw_ubn_valid("22099132") is not False:
        fails.append("corrupted Taiwan Unified Business Number accepted")
    if tw_ubn_valid("2209913") is not None:
        fails.append("seven digits accepted as a Taiwan Unified Business Number")
    ev_tw, _ = collect(id_="22099131")
    if not any(lvl == MEDIUM and code == "TW" for lvl, code, _ in ev_tw):
        fails.append("the Taiwan Unified Business Number did not produce a medium TW signal")
    v, codes = decide(ev_tw)
    if v == "RESOLVED" or "TW" not in codes:
        fails.append("eight digits were resolved to a single country: %s %s" % (v, codes))

    # 12. Korea: business registration number. Reference — 124-81-00998
    #     (Samsung Electronics, 삼성전자), live control on 2026-09-02 via GLEIF
    #     (registeredAs) and the NTS. The 3-2-5 pattern is a strong signal;
    #     the same digits without dashes is a medium one.
    if kr_brn_valid("124-81-00998") is not True:
        fails.append("reference Korean business registration number rejected")
    if kr_brn_valid("124-81-00999") is not False:
        fails.append("corrupted Korean business registration number accepted")
    v, codes = decide(collect(id_="124-81-00998")[0])
    if (v, codes) != ("RESOLVED", ["KR"]):
        fails.append("the Korean business registration number in 3-2-5 form did not resolve KR: %s %s"
                     % (v, codes))
    ev_crn, _ = collect(id_="110111-0000000")
    if not any(lvl == MEDIUM and code == "KR" for lvl, code, _ in ev_crn):
        fails.append("the 13-digit Korean corporate registration number did not produce a medium signal")
    if any(lvl == STRONG for lvl, _, _ in ev_crn):
        fails.append("the Korean corporate registration number produced a strong signal, even though "
                     "the check digit was abolished as of 2025-01-31")

    if fails:
        print("SELFTEST FAILED — %d issue(s)" % len(fails))
        for f in fails:
            print("   - %s" % f)
        return 1
    print("Selftest passed: 16 checks.")
    print("The tool catches a corrupted identifier, does not choose a country by a")
    print("vote among weak signals, surfaces a mismatch between the entity and the")
    print("payment, resolves a country name after a rename, and STOPS on an")
    print("ambiguous name.")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--recognize", action="store_true")
    ap.add_argument("--id")
    ap.add_argument("--vat")
    ap.add_argument("--iban")
    ap.add_argument("--swift", help="counterparty's SWIFT/BIC bank identifier")
    ap.add_argument("--name")
    ap.add_argument("--address")
    ap.add_argument("--domain")
    ap.add_argument("--phone")
    ap.add_argument("--algo", metavar="CODE-OR-NAME")
    ap.add_argument("--card", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        return selftest()
    if a.card:
        print(card())
        return 0
    if a.algo:
        code, why = resolve(a.algo)
        if not code:
            print("STOP. %s" % why)
            return 1
        if code != a.algo.upper():
            print("Name resolved: «%s» -> %s (%s)\n" % (a.algo, code, why))
        row = load_registry().get(code)
        if row:
            title, note = READINESS.get(row["status"], ("?", "?"))
            print("READINESS LEVEL: %s — %s\n" % (title, note))
        print(show(code))
        return 0
    if a.recognize or any([a.id, a.vat, a.iban, a.name, a.address, a.domain,
                           a.phone, a.swift]):
        print(recognize(id_=a.id, vat=a.vat, iban=a.iban, name=a.name,
                        address=a.address, domain=a.domain, phone=a.phone,
                        swift=a.swift))
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
