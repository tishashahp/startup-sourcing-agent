"""Company name cleaning, so the same company is recognised across lists."""
import re, html
LEGAL = r"\b(private|pvt|limited|ltd|llp|opc|one person company|inc|m/s)\b\.?"
GENERIC = {"technologies","technology","tech","innovations","innovation","labs","lab","systems","system",
           "solutions","india","ai","robotics","semiconductors","semiconductor","ventures","industries","services","software"}
def clean(name):
    n = html.unescape(re.sub(r"\s+", " ", name or "")).strip(" .,-")
    n = re.sub(r"^(m/s\.?|ms\.)\s+", "", n, flags=re.I)
    return re.sub(r"\s+", " ", re.sub(r"\(\s*\)", " ", re.sub(LEGAL, " ", n, flags=re.I))).strip(" .,-") or n
def key(name):
    return re.sub(r"[^a-z0-9]", "", clean(name).lower())
def loose(name):
    w = re.findall(r"[a-z0-9]+", clean(name).lower())
    while len(w) > 1 and w[-1] in GENERIC: w.pop()
    k = "".join(w)
    return k if len(k) >= 5 and k not in GENERIC else ""
