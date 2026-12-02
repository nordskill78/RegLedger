# -*- coding: utf-8 -*-
"""China Unified Social Credit Code check (统一社会信用代码).

Analogous to an IBAN checksum check: lets you discard a fabricated
or corrupted code BEFORE querying any source. The probability of a
random code passing the check is roughly 1 in 31.

Also parses the code into fields: registering authority, entity type,
territory code (a territory mismatch with the stated address is a separate signal).

BUILT-IN POSITIVE CONTROL: the module is not considered sound until
all reference codes from official Chinese documents check out.
This is exactly how a bug was caught in the first implementation.

Usage:
    python tools/uscc.py 91320582MA1WG32Y4C
    python tools/uscc.py --selftest
"""
import sys

CHARS = "0123456789ABCDEFGHJKLMNPQRTUWXY"      # 31 characters, without I O S V Z
WEIGHTS = [pow(3, i, 31) for i in range(17)]    # GB 32100-2015

# Reference codes from official Chinese documents. Do not remove.
CONTROL = [
    "91330100799655058B",   # Hangzhou
    "91110108MA009HJB3M",   # Beijing, from a currency administration document
    "9111030260002492XA",   # Beijing, from a Ministry of Finance document
]

ORG = {"1": "市场监管部门 (business registration)",
       "5": "民政部门 (public organizations)",
       "9": "市场监管部门 (工商)",
       "Y": "其他"}

TYPE = {"1": "企业 (enterprise)", "2": "个体工商户 (sole proprietor)",
        "3": "农民专业合作社", "9": "other"}

PROVINCE = {
    "11": "Beijing", "12": "Tianjin", "13": "Hebei", "14": "Shanxi",
    "15": "Inner Mongolia", "21": "Liaoning", "22": "Jilin",
    "23": "Heilongjiang", "31": "Shanghai", "32": "Jiangsu", "33": "Zhejiang",
    "34": "Anhui", "35": "Fujian", "36": "Jiangxi", "37": "Shandong",
    "41": "Henan", "42": "Hubei", "43": "Hunan", "44": "Guangdong",
    "45": "Guangxi", "46": "Hainan", "50": "Chongqing", "51": "Sichuan",
    "52": "Guizhou", "53": "Yunnan", "54": "Tibet", "61": "Shaanxi",
    "62": "Gansu", "63": "Qinghai", "64": "Ningxia", "65": "Xinjiang",
}

KNOWN_DIVISION = {"320582": "Zhangjiagang (Jiangsu — Suzhou)"}


def verify(code):
    """-> (ok, expected_char_or_reason)"""
    c = (code or "").strip().upper().replace(" ", "")
    if len(c) != 18:
        return False, "length %d, expected 18" % len(c)
    bad = [ch for ch in c if ch not in CHARS]
    if bad:
        return False, "invalid characters: %s (I O S V Z are not used in the code)" % " ".join(bad)
    vals = [CHARS.index(ch) for ch in c]
    s = sum(vals[i] * WEIGHTS[i] for i in range(17))
    exp = CHARS[(31 - (s % 31)) % 31]
    return exp == c[17], exp


def parse(code):
    c = code.strip().upper()
    prov = PROVINCE.get(c[2:4], "unknown province code")
    div = KNOWN_DIVISION.get(c[2:8], "")
    out = [
        "Registering authority : %s — %s" % (c[0], ORG.get(c[0], "unknown")),
        "Entity type           : %s — %s" % (c[1], TYPE.get(c[1], "unknown")),
        "Territory code        : %s — %s%s" % (c[2:8], prov, (" · " + div) if div else ""),
        "Organization code     : %s" % c[8:17],
        "Check character       : %s" % c[17],
    ]
    return "\n".join(out)



# --------------------------------------------------------------------------
# Entity category by permitted business scope: factory or trader.
# This is a classification step, not a search step: it parses a document
# ALREADY OBTAINED. The control for this step is a truth table, not a
# non-empty result set.
# --------------------------------------------------------------------------
FACTORY_WORDS = ("生产", "制造", "加工", "组装")
TRADER_WORDS = ("销售", "批发", "零售", "贸易", "进出口", "代理")


def scope_kind(scope):
    """Permitted business scope -> 'factory' / 'trader' / 'both' / None.

    ⛔ 'both' is NOT 'factory'. Mixed wording is common, and silently
    picking manufacturing out of it is forbidden.
    """
    s = scope or ""
    if not s.strip():
        return None
    f = any(w in s for w in FACTORY_WORDS)
    t = any(w in s for w in TRADER_WORDS)
    if f and t:
        return "both"
    if f:
        return "factory"
    if t:
        return "trader"
    return None


def scope_selftest():
    cases = [
        ("生产、加工各类气动工具", "factory"),
        ("五金产品的批发、零售及进出口业务", "trader"),
        ("电子产品的生产、销售及进出口", "both"),
        ("企业管理咨询", None),
        ("", None),
    ]
    bad = [(s, want, scope_kind(s)) for s, want in cases if scope_kind(s) != want]
    if bad:
        print("BUSINESS SCOPE PARSING CONTROL FAILED:")
        for s, want, got in bad:
            print("   %r expected %r, got %r" % (s[:30], want, got))
        return False
    print("Business scope parsing control passed on %d cases, "
          "including mixed and empty." % len(cases))
    return True


def selftest():
    bad = [c for c in CONTROL if not verify(c)[0]]
    if bad:
        print("POSITIVE CONTROL FAILED on reference codes: %s" % ", ".join(bad))
        print("Module is broken. Check results DO NOT COUNT.")
        return False
    print("Positive control passed on %d reference codes." % len(CONTROL))
    return scope_selftest()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if not args or "--selftest" in args:
        sys.exit(0 if selftest() else 2)
    if not selftest():
        sys.exit(2)
    print()
    for code in args:
        ok, exp = verify(code)
        print("CODE: %s" % code)
        if ok:
            print("  CHECKSUM VALID")
            print(parse(code))
            print("  Note: a valid checksum does NOT mean the code belongs to "
                  "the stated company. It only rules out a fabricated code or a typo.")
        else:
            print("  CHECKSUM INVALID: %s" % exp)
            print("  The code cannot be genuine. Request the registration certificate.")
        print()
