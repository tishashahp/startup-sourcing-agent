"""One small reader per source. Each returns a list of dicts, and none of them touches the database.
Every item has a name, the source's own sector label, what the company does, and any facts the source gives."""
import csv, html, io, json, os, re, time, zipfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from . import fetch
def strip(s): return re.sub(r"\s+"," ",html.unescape(html.unescape(re.sub(r"<[^>]+>"," ",s or ""))).replace("\ufffd","-")).strip()
def pieces(s):
    """The visible bits of text in a card, in order."""
    return [t for t in (strip(x) for x in re.split(r"<[^>]+>", re.sub(r"<!--.*?-->|<svg.*?</svg>","",s,flags=re.S))) if t]
def first(pat, s, d=""):
    m = re.search(pat, s, re.S|re.I); return m[1] if m else d
def item(name, label="", detail="", link="", facts=None, **more): return dict(name=strip(name), label=strip(label), detail=strip(detail), link=link, facts=facts or {}, **more)

# ---- IITs and IISc
def iit_bombay(raw=None):
    """SINE. The page carries its whole list as data, with founders and year."""
    url = "https://www.sineiitb.org/portfolio/"; raw = raw or fetch.get(url)
    data = "".join(json.loads(x) for x in re.findall(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', raw, re.S))
    def text(v):
        m = re.fullmatch(r"\$([0-9a-f]+)", v)      # long text is kept further down the page under a short code
        if not m: return v
        t = re.search(rf"(?:^|\n){m[1]}:T([0-9a-f]+),", data)
        return data[t.end():].encode()[:int(t[1],16)].decode(errors="ignore") if t else ""
    out = []
    for part in data.split('"__component":"portfolio.incubation"')[1:]:
        f = lambda k: text(json.loads(first(rf'"{k}":("(?:[^"\\]|\\.)*")', part, '""')))
        y = re.search(r"(\d{4})-\d{4}", f("year_of_incubation"))
        out.append(item(f("title"), f("sector"), f("description"), url, {"founders":strip(f("founder_name")),"year":int(y[1]) if y else None}, website=f("website")))
    return out
MADRAS_SECTORS = {1:"space",2:"materials",3:"AI",4:"sensors",5:"chips",7:"networks",8:"robotics",9:"quantum",11:"mobility",15:"energy",22:"cyber security",23:"defence"}
MADRAS_WORDS = ["data","vision","indust","software","sensor","intellig","engine","voice","electric","system","platform","power","material","a","e","i","o","s","n"]
def iit_madras(open_page=None):
    """A sector page shows ten startups and says how many there are. Where there are more, the site's own search box brings up the others."""
    url = "https://respark.iitm.ac.in/startup-directory"; read = open_page or (lambda q: (time.sleep(0 if os.environ.get("REPLAY") else 1), fetch.get(f"{url}?{q}"))[1]); out = {}
    def cards(raw):
        for card in re.split(r'<article[^>]*class="[^"]*company-card', raw)[1:]:
            card = card.split("</article>")[0]; name = strip(first(r'<h2[^>]*company-name[^>]*>(.*?)</h2>', card))
            tags = [strip(x) for x in re.findall(r'<a[^>]*badge-custom[^>]*>(.*?)</a>', card, re.S)]; y = next((int(t) for t in tags if re.fullmatch(r"20\d\d", t)), None)
            if name: yield name, item(name, ", ".join(t for t in tags if not t.isdigit()), first(r'<p[^>]*company-tagline[^>]*>(.*?)</p>', card), url, {"year":y}, city=(pieces(first(r'<p[^>]*company-meta[^>]*>(.*?)</p>', card)) or [""])[0])
    for n in MADRAS_SECTORS:
        try: raw = read(f"sector%5B%5D={n}")
        except fetch.FetchError: continue
        here = dict(cards(raw))
        want = int(first(rf'name="sector\[\]" value="{n}".*?filter-pill-count">(\d+)<', raw, "0"))
        for w in MADRAS_WORDS:
            if len(here) >= want: break
            try: here.update(cards(read(f"sector%5B%5D={n}&search={w}")))
            except fetch.FetchError: pass
        out.update(here)
    return list(out.values())
def iit_kanpur(raw=None):
    url = "https://siicincubator.com/startups"; raw = raw or fetch.rendered(url); out, desc = [], ""
    for m in re.finditer(r'<div[^>]*\btitle="([^"]*)"|<h1[^>]*line-clamp-1[^>]*>(.*?)</h1>', raw, re.S):
        if m[2] is None: desc = m[1]
        else: out.append(item(m[2], "", desc, url)); desc = ""
    return out
def iit_delhi(raw=None):
    url = "https://fitt-iitd.in/web/currentstartups"; raw = raw or fetch.get(url)
    return [item(first(r"<h5[^>]*>(.*?)</h5>", c), "", first(r"<p[^>]*>(.*?)</p>", c), url) for c in re.split(r'<div[^>]*class="[^"]*incubated_company', raw)[1:]]
def iit_roorkee(raw=None):
    url = "https://tides.iitr.ac.in/portfolio"; raw = raw or fetch.get(url); out = []
    for c in re.split(r"<article\b", raw)[1:]:
        p = pieces("<article "+c.split("</article>")[0])
        i = next((i for i, t in enumerate(p) if t.lower() in ("current","graduated")), None)
        if i: out.append(item(p[0], " ".join(p[i+1:]), " ".join(p[1:i]), url))
    return out
def iit_hyderabad(raw=None):
    url = "https://itic.iith.ac.in/startups"; raw = raw or fetch.rendered(url)
    return [item(first(r"<h2[^>]*>(.*?)</h2>", c), "", first(r"<p[^>]*>(.*?)</p>", c), url) for c in re.split(r'class="[^"]*app-download-content', raw)[1:] if "<h2" in c]
def iisc_fsid(raw=None):
    """Only the first page opens without clicking. The deep tech names from the later pages are in manual.csv."""
    url = "https://www.fsid-iisc.in/our-startups/"; raw = raw or fetch.get(url); out = []
    for c in re.split(r'class="[^"]*company-item-row', raw)[1:]:
        part = lambda k: re.split(r'<div[^>]*class="[^"]*(?:\bdescription\b|social-links)', re.split(rf'<div[^>]*class="[^"]*\b{k}\b[^"]*"[^>]*>', c, maxsplit=1)[-1])[0]
        out.append(item(first(r"<h5[^>]*>(.*?)</h5>", c), part("domain"), part("description"), url))
    return [x for x in out if x["name"]]
def artpark(raw=None):
    url = "https://www.artpark.in/portfolio"; raw = raw or fetch.get(url); out = []
    for card in re.split(r"<a data-company\b", raw)[1:]:
        card = card.split("</a>")[0]
        m = re.search(r'font-size:17px[^>]*>(.*?)</div>\s*<div[^>]*>(.*?)</div>', card, re.S)
        if m: out.append(item(m[1], first(r'data-domains="([^"]*)"', card), m[2], url, trusted=True))
    return out

# ---- IIMs
IIMA_NAMES = {"neuralzome.com":"Neuralzome","antsceramics.com":"ANTS Ceramics","noponano.com":"NoPo Nanotechnologies","sagardefence.com":"Sagar Defence Engineering",
  "quintranshyperloop.com":"Quintrans","eplane.ai":"The ePlane Company","e-trnl.energy":"e-TRNL Energy","ideaforge.co.in":"ideaForge","detecttechnologies.com":"Detect Technologies",
  "unboxrobotics.com":"Unbox Robotics","pacerobotics.net":"PACE Robotics","bellatrixaerospace.com":"Bellatrix Aerospace","agnikul.in":"Agnikul Cosmos","arkleenergy.com":"ARKLE Energy",
  "nabhdrishti.in":"Nabhdrishti Aerospace","cleanelectric.in":"Clean Electric","morphing.in":"Morphing Machines","galaxeye.space":"GalaxEye","nanopix-iss.com":"NanoPix",
  "astrogatelabs.com":"Astrogate Labs","orbitt.space":"Orbitt Space","olee.space":"Olee Space","articulussurgical.com":"Articulus Surgical","chara.co.in":"Chara Technologies"}
def iim_ahmedabad(raw=None, describe=None):
    """IIMA Ventures marks its own deep tech companies. It shows logos only, so what each one does comes from its own website."""
    url = "https://iimaventures.com/portfolio/"; raw = raw or fetch.get(url); out = {}
    for c in re.split(r'class="(?=[^"]*wg-prj-media-content--box)', raw)[1:]:
        if "deep-tech" not in c.split('"')[0]: continue
        site = first(r'<a[^>]*href="([^"]+)"', c); host = fetch.domain(site)
        stem = re.sub(r"\.\w+$","",first(r'<img[^>]*src="[^"]*/([^"/]+)"', c)); stem = re.sub(r"(?i)[-_ ]?(events?|intern|logo|\d+)\b","",stem)
        name = IIMA_NAMES.get(host) or re.sub(r"[-_]+"," ",stem).strip().title()
        if name: out[host or name] = item(name, "", "", url, website=site, trusted=True)
    out = list(out.values())
    with ThreadPoolExecutor(8) as ex:
        for x, d in zip(out, ex.map(describe or fetch.describe, [x["website"] for x in out])): x["detail"] = strip(d)
    return out
def iim_calcutta(raws=None):
    url = "https://www.iimcip.org/our-network/entrepreneur/list"; out = {}
    for n in range(1, 12):
        raw = (raws[n-1] if n <= len(raws) else "") if raws is not None else fetch.get(f"{url}?page={n}"); before = len(out)
        for c in re.split(r'class="[^"]*mentor-list', raw)[1:]:
            name = strip(first(r"<h2[^>]*>(.*?)</h2>", c)); p = pieces(c)
            at = next((i for i, t in enumerate(p) if t.startswith("Executive Summary")), None)
            if name: out[name] = item(name, " ".join(re.findall(r'<span[^>]*label-default[^>]*>(.*?)</span>', c, re.S)), p[at+1] if at is not None and at+1 < len(p) else "", url, website=strip(first(r'<a[^>]*anchorLink[^>]*>(.*?)</a>', c)))
        if len(out) == before: break
    return list(out.values())

# ---- Investors and accelerators
def y_combinator(raws=None):
    base = "https://www.ycombinator.com/companies/"
    if raws is None: raws = [fetch.get(base+p) for p in ("industry/ai/india","industry/b2b/india","industry/engineering-product-and-design/india","industry/saas/india","location/india")]
    out = {}
    for raw in raws:
        for c in re.split(r'<li[^>]*class="(?=[^"]*\bmy-2\b)', raw)[1:]:
            p = pieces("<li "+c.split("</li>")[0])
            if len(p) < 6: continue
            text = max(p, key=len); i = p.index(text); y = re.search(r"\b[A-Z]{1,2}(20\d\d)\b", " ".join(p[:i])); staff = re.search(r"([\d,]+) employees", " ".join(p[:i]))
            out[p[0]] = item(p[0], ", ".join(p[i+1:]), text, base+"location/india", {"year":int(y[1]) if y else None,"public":"Public" in p[:i],"acquired":"Acquired" in p[:i] or "Inactive" in p[:i],"staff":int(staff[1].replace(",","")) if staff else None})
    return list(out.values())
def antler(raw=None):
    url = "https://www.antler.co/portfolio"; raw = raw or fetch.get(url); out = {}
    for c in re.split(r'<article[^>]*class="[^"]*company_wrap', raw)[1:]:
        c = c.split("</article>")[0]; tags = [strip(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", c, re.S)]
        if "India" not in tags: continue
        name = strip(first(r"<h3[^>]*>(.*?)</h3>", c)); y = next((int(t) for t in tags if re.fullmatch(r"20\d\d", t)), None)
        if name: out[name] = item(name, ", ".join(t for t in tags if t != "India" and not t.isdigit()), first(r"<p[^>]*>(.*?)</p>", c), url, {"year":y})
    return list(out.values())

# ---- Government lists
def seed_fund(raw=None):
    raw = raw or fetch.get("https://seedfundapi.startupindia.gov.in:3535/api/getStartupportfoliolist"); out = []
    for r in json.loads(raw)["data"]:
        out.append(item(r["name_of_entity"], f"{r.get('Industry') or ''}, {r.get('Sector') or ''}", (r.get("about_startup") or "")[:400], "https://seedfund.startupindia.gov.in/startup_portfolio",
            city=r.get("city_name"), state=r.get("state_name"), website=r.get("website_url"), linkedin=r.get("linkedin_link")))
    return out
def chip_scheme(raw=None):
    url = "https://chips-dli.gov.in/DLI/edatoolsSupport"; raw = raw or fetch.rendered(url); out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", raw, re.S|re.I):
        c = [strip(x) for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S|re.I)]
        if len(c) >= 4 and c[0].rstrip(".").isdigit(): out.append(item(c[1], "Semiconductor", "Given government chip design tools", url, state=c[2].title(), city=c[3]))
    return out

# ---- Funding news
NEWS_LABEL = {"ai":"AI","defencetech":"Defence","spacetech":"Space tech","semiconductors":"Semiconductor","robotics":"Robotics","quantum":"Quantum","advancedmaterials":"Advanced materials","nanotech":"Nanotech"}
VERB = r"(?:reportedly )?(?:raises|bags|secures|lands|picks up)"
def parse_title(t):
    """Company, amount in US$ million and stage from a funding headline. Returns None when it isn't clear."""
    if re.search(r"\b(fund (?:closes|raises)|raises? .*\b(?:debut|maiden|new|first|second|third) fund|closes its)\b", t, re.I): return None
    name = None
    m = re.match(rf"(.+?) {VERB}\b", t)
    if m:
        name = re.sub(r"^.*?\b(?:spin-?out|spin-?off|start-?up|backed|marketplace|platform|executive['’]s)\s+", "", m[1])
        name = re.sub(r"^(?:[A-Z][\w-]+(?: [A-Z][\w-]+)?)['’]s\s+", "", name)
    else:
        m = re.search(r"\bleads ([A-Z][\w.-]*(?: [A-Z][\w.-]*)?)['’]s\b.*\bround\b", t) or re.search(r"\b(?:round|bet|stake|investment)\b.{0,40}?\b(?:in|backing)\s+(?:[A-Z]\w+['’]s\s+)?([A-Z][\w.-]*(?: [A-Z][\w.-]*){0,3})(?= to | for |,|$)", t)
        if m: name = m[1]
    if not name or len(name.split()) > 5 or not name[0].isalnum() or re.search(r"\b(says|start-?ups|deep tech|Ventures|Capital|Fund)\b", name): return None
    usd = None
    m = re.search(r"\$([\d.,]+)\s*(million|billion|M\b)", t)
    if m and "valuation" not in t[m.end():m.end()+12]: usd = float(m[1].replace(",",""))*(1000 if m[2]=="billion" else 1)
    m = re.search(r"₹([\d.,]+)\s*crore", t)
    if m: usd = round(float(m[1].replace(",",""))/9.0, 1)
    st = re.search(r"pre-ipo|pre-seed|seed|pre-series a|series [a-f]", t, re.I)
    if usd is None and not st and not re.search(r"\b(round|funding|bet)\b", t, re.I): return None     # news about orders or capacity, not a round
    return dict(name=name.strip(), usd_m=usd, stage=st[0].lower() if st else "")
def deeptech_news(raw=None):
    raw = raw or fetch.get("https://thedeeptech.in/articles.json"); out = []
    for s in json.loads(raw)["stories"]:
        label, p = NEWS_LABEL.get(s.get("category")), parse_title(s["title"])
        if not (label and p): continue
        v = re.search(r"\$([\d.,]+) (million|billion) valuation", s["title"])
        out.append(item(p["name"], label, s["title"], s["url"], {"usd_m":p["usd_m"],"stage":p["stage"],"date":s["publishedAt"][:10],
            "valuation_m":float(v[1].replace(",",""))*(1000 if v[2]=="billion" else 1) if v else None}, trusted=True))
    return out

# ---- monthly registrations, from the file saved in inbox
HARD = {"Chips":r"semicon|silicon|vlsi|chip(?!s? ?(?:food|snack))|photonic","Robotics":r"robot|autonom|drone|unmanned|uav|humanoid",
  "Defence and space":r"aerospace|defen[cs]e|space ?tech|satell|avionic|orbital|propulsion","Quantum":r"quantum",
  "Security":r"cyber|encrypt|crypto(?:graph|logiq)","Sensors":r"\bneuro|sensor|nanotech|embedded|compute\b|inference|lidar|radar",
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
        if sector: out.append(item(name, sector, "Registered in "+m[3], "https://www.mca.gov.in", {"year":int(m[3])}, cin=cin, state=m[2], trusted=True))
    return out, total
def manual(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [item(r["company"], r["sector"], r["note"], r["link"], {"order":r.get("customer_order","").strip().lower()=="yes","founders":r.get("founders") or ""}, source=r["source"], trusted=True)
                for r in csv.DictReader(f) if r["company"].strip()]
