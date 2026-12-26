"""One small reader per source. Each returns a list of dicts, and none of them touches the database."""
import csv, html, json, re, zipfile, io
import xml.etree.ElementTree as ET
from . import fetch
strip = lambda s: re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",s))).strip()

SEED_SECTORS = {"AI":"AI","Technology Hardware":"Hardware","Aeronautics Aerospace & Defence":"Defence and space",
  "Internet of Things":"Hardware","Enterprise Software":"Enterprise software","Robotics":"Robotics",
  "Security Solutions":"Security","Telecommunication & Networking":"Hardware","Analytics":"AI","Computer Vision":"AI"}
norm = lambda s: re.sub(r"[^a-z]","",(s or "").lower())
_SEED = {norm(k):v for k,v in SEED_SECTORS.items()}

def seed_fund(raw=None):
    raw = raw or fetch.get("https://seedfundapi.startupindia.gov.in:3535/api/getStartupportfoliolist")
    out = []
    for r in json.loads(raw)["data"]:
        sector = _SEED.get(norm(r.get("Industry")))
        if not sector: continue
        num = lambda k: int(float(r.get(k) or 0))
        facts = {"team":num("noofemployee"),"angel":num("angel_funding"),"vc":num("vc_funding"),
                 "trials":str(r.get("fieldtrials") or "").startswith("Completed"),
                 "launched":str(r.get("marketlaunch") or "").startswith("Completed")}
        out.append(dict(name=r["name_of_entity"], sector=sector, detail=r.get("Sector") or "", city=r.get("city_name"),
            state=r.get("state_name"), website=r.get("website_url"), linkedin=r.get("linkedin_link"),
            link="https://seedfund.startupindia.gov.in/startup_portfolio", facts=facts))
    return out

def chip_scheme(raw=None):
    url = "https://chips-dli.gov.in/DLI/edatoolsSupport"
    raw = raw or fetch.rendered(url)
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", raw, re.S|re.I):
        c = [strip(x) for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S|re.I)]
        if len(c) >= 4 and c[0].rstrip(".").isdigit():
            out.append(dict(name=c[1], sector="Chips", detail="Given government chip design tools", state=c[2].title(), city=c[3], link=url, facts={}))
    return out

def artpark(raw=None):
    url = "https://www.artpark.in/portfolio"
    raw = raw or fetch.get(url)
    out = []
    for card in re.split(r"<a data-company\b", raw)[1:]:
        card = card.split("</a>")[0]
        m = re.search(r'font-size:17px[^>]*>(.*?)</div>\s*<div[^>]*>(.*?)</div>', card, re.S)
        if not m: continue
        dom = html.unescape((re.search(r'data-domains="([^"]*)"', card) or [0,""])[1])
        kind = (re.search(r'data-programme-of="([^"]*)"', card) or [0,""])[1]
        sector = "Defence and space" if "Defence" in dom else "Robotics" if "Robot" in dom else "AI" if re.search(r"\bAI\b|Artificial",dom) else "Deep tech"
        out.append(dict(name=strip(m[1]), sector=sector, detail=strip(m[2]), link=url, facts={"kind":kind}))
    return out

NEWS_SECTOR = {"ai":"AI","defencetech":"Defence and space","spacetech":"Defence and space","semiconductors":"Chips",
  "robotics":"Robotics","quantum":"Quantum","advancedmaterials":"Deep tech","nanotech":"Deep tech"}
VERB = r"(?:reportedly )?(?:raises|bags|secures|lands|picks up)"
def parse_title(t):
    """Company, amount in US$ million and stage from a funding headline. Returns None when it isn't clear."""
    if re.search(r"\b(fund (?:closes|raises)|raises? .*\b(?:debut|maiden|new|first|second|third) fund|closes its)\b", t, re.I): return None
    name = None
    m = re.match(rf"(.+?) {VERB}\b", t)
    if m:
        name = re.sub(r"^.*?\b(?:spin-?out|spin-?off|start-?up|backed)\s+", "", m[1])
        name = re.sub(r"^(?:[A-Z][\w-]+(?: [A-Z][\w-]+)?)['’]s\s+", "", name)
    else:
        m = re.search(r"\b(?:round|bet|stake|investment)\b.{0,40}?\b(?:in|backing)\s+(?:[A-Z]\w+['’]s\s+)?([A-Z][\w.-]*(?: [A-Z][\w.-]*){0,3})(?= to | for |,|$)", t)
        if m: name = m[1]
        else:
            m = re.search(r"\bleads ([A-Z][\w.-]*(?: [A-Z][\w.-]*)?)['’]s\b.*\bround\b", t)
            if m: name = m[1]
    if not name or len(name.split()) > 5 or not name[0].isalnum() or re.search(r"\b(says|start-?ups|deep tech|Ventures|Capital|Fund)\b", name): return None
    usd = None
    m = re.search(r"\$([\d.,]+)\s*(million|billion)", t)
    if m and "valuation" not in t[m.end():m.end()+12]: usd = float(m[1].replace(",",""))*(1000 if m[2]=="billion" else 1)
    m = re.search(r"₹([\d.,]+)\s*crore", t)
    if m: usd = round(float(m[1].replace(",",""))/9.0, 1)
    st = re.search(r"pre-seed|seed|pre-series a|series [a-f]", t, re.I)
    return dict(name=name.strip(), usd_m=usd, stage=st[0].lower() if st else "")
def deeptech_news(raw=None):
    raw = raw or fetch.get("https://thedeeptech.in/articles.json")
    out = []
    for s in json.loads(raw)["stories"]:
        sector, p = NEWS_SECTOR.get(s.get("category")), parse_title(s["title"])
        if sector and p:
            out.append(dict(name=p["name"], sector=sector, detail=s["title"], link=s["url"],
                facts={"usd_m":p["usd_m"],"stage":p["stage"],"date":s["publishedAt"][:10]}))
    return out

# ---- monthly registrations, from the file saved in inbox
HARD = {"Chips":r"semicon|silicon|vlsi|chip(?!s? ?(?:food|snack))|photonic","Robotics":r"robot|autonom|drone|unmanned|uav|humanoid",
  "Defence and space":r"aerospace|defen[cs]e|space ?tech|satell|avionic|orbital|propulsion","Quantum":r"quantum",
  "Security":r"cyber|encrypt|crypto(?:graph|logiq)","Deep tech":r"\bneuro|sensor|nanotech|embedded|compute\b|inference|lidar|radar",
  "AI":r"\bA\.?I\b|\bintelligence\b"}
OK_CODES = {"26","27","28","30","33","61","62","63","71","72"}
NOT_TECH = r"academy|institute|tours|foods?|education|security services|guard|consultan|marketing|trading|hospital|school"
def xlsx_rows(blob):
    z = zipfile.ZipFile(io.BytesIO(blob)); ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        shared = ["".join(t.text or "" for t in si.iter(ns+"t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(ns+"si")]
    for n in sorted(x for x in z.namelist() if x.startswith("xl/worksheets/sheet")):
        for row in ET.fromstring(z.read(n)).iter(ns+"row"):
            d = {}
            for i, c in enumerate(row.iter(ns+"c")):
                col = re.sub(r"\d","",c.get("r") or "") or str(i); v = c.find(ns+"v")
                d[col] = shared[int(v.text)] if c.get("t")=="s" and v is not None else "".join(t.text or "" for t in c.iter(ns+"t")) if c.get("t")=="inlineStr" else (v.text if v is not None else "") or ""
            yield n, d
def registrations(blob):
    out, total, sheet, cols = [], 0, None, None
    for n, d in xlsx_rows(blob):
        if n != sheet: sheet, cols = n, None
        if cols is None:
            up = {k:str(v).upper() for k,v in d.items()}
            ci = next((k for k,v in up.items() if re.search(r"\b(CIN|LLPIN)\b",v)), None)
            nm = next((k for k,v in up.items() if "NAME" in v), None)
            if ci and nm: cols = (ci, nm)
            continue
        cin, name = str(d.get(cols[0],"")).strip(), str(d.get(cols[1],"")).strip()
        if not cin or not name: continue
        total += 1
        m = re.match(r"^[LU](\d{2})\d{3}([A-Z]{2})(\d{4})", cin)
        if not m or m[1] not in OK_CODES or re.search(NOT_TECH, name, re.I): continue
        sector = next((s for s,p in HARD.items() if re.search(p, name, re.I)), None)
        if sector: out.append(dict(name=name, cin=cin, sector=sector, detail="Registered in "+m[3], state=m[2], founded=m[3], link="https://www.mca.gov.in", facts={}))
    return out, total
def manual(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [dict(name=r["company"], sector=r["sector"], detail=r["note"], link=r["link"], source=r["source"],
                facts={"order":r.get("customer_order","").strip().lower()=="yes"}) for r in csv.DictReader(f) if r["company"].strip()]
