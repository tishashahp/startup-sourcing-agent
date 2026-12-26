"""Checks every reader on a small copy of its page, then runs the whole agent twice. No internet needed."""
import io, json, pathlib, sys, tempfile, zipfile
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import run
from agent import deeptech, directors, fetch, sources
from agent.names import key, loose
names = lambda items: [i["name"] for i in items]
# ---- headlines
T = {"IIT Madras spin-out InCore Semiconductors raises a Series A from ENRISSION and Peak XV to build RISC-V and edge AI chip IP":"InCore Semiconductors",
"IIT Bombay spin-out Relsym raises a seed round led by Ideaspring Capital to predict how chips age before they fail":"Relsym",
"Unmannd raises ₹47.65 crore seed round led by Accel to build high-altitude cargo drones and counter-drone interceptors":"Unmannd",
"Gruhas leads ₹20 crore seed round in Hyderabad's ARKLE Energy to scale vanadium flow batteries tenfold and install a system at DRDO":"ARKLE Energy",
"RTP Global leads Isomorph's $3.5 million seed round to govern employee-built apps and AI agents inside company clouds":"Isomorph",
"YourNest makes the first bet from its new deep-tech fund, backing Jodhpur's GroKalp H2CNT to make battery-grade carbon nanotubes from methane":"GroKalp H2CNT",
"Garuda Aerospace reportedly raises $10 million pre-IPO at a $320 million valuation":"Garuda Aerospace",
"E2E Networks secures another 12.8 MW of data centre capacity, taking its AI cloud footprint to 27.4 MW":None,
"Blume Ventures closes its fifth fund at ₹2,400 crore with the RDI Fund and SIDBI leading its Indian investors":None,
"IndiaAI Mission leads Soket AI's $27 million seed round, mostly in GPUs, after VCs balked":"Soket AI",
"Ex-Infosys executive's AidenAI raises $32 million led by A91 Partners to take enterprise AI agents into production":"AidenAI",
"IIT Bombay, IIT Madras and IIT Kanpur set up their own deep-tech VC funds, together targeting ₹1,450 crore":None}
for t, want in T.items():
    got = sources.parse_title(t); assert (got and got["name"]) == want, (t, got)
# ---- filter
C = deeptech.check
assert C("Semiconductor","Software products to analyze reliability of CMOS technology")[0]=="Chips"
assert C("","Custom UAV and drone systems for defence applications")[0]=="Space, aviation and defence"
assert C("AI & Data Science","AI decision-review tools for cricket")==(None,"consumer")
assert C("ai, consumer","Kaju is your proactive personal assistant")==(None,"consumer")
assert C("MedTech","Low cost arterial pulse wave analyzer with AI")==(None,"health and biology")
assert C("Food & Beverages","AI kitchen")==(None,"consumer") and C("SaaS","Billing for shops")[1]=="no deep tech words found"
assert C("AI-enabled Cognitive Computing","AI models for R&D and defense")[0] in ("AI","Space, aviation and defence")
assert C("Mobility & Transport","Electric eVTOL aircraft for urban air mobility")[0]=="Space, aviation and defence"      # transport is not sport
assert C("AI","Aircraft health monitoring, ordered by the Indian Navy")[0] and C("","Collaborative robots for vegetable farms")[0]=="Robotics and drones"
assert C("Aerospace, Healthcare, Medical, Semiconductors","Sensors")[0]=="Chips"
# ---- one small page per source
rec = lambda t,y,s,f,d: '{"__component":"portfolio.incubation","title":%s,"year_of_incubation":"%s","founder_name":%s,"description":%s,"website":null,"sector":"%s  ","tags":[]}' % (json.dumps(t),y,json.dumps(f),json.dumps(d),s)
data = "["+rec("Relsym Solutions Pvt Ltd","Y-2026-2027","Semiconductor","Souvik Mahapatra, Sahana Mukherjee",'Software to analyze "reliability" of CMOS')+","+rec("Old Robots Pvt Ltd","Y-2008-2009","Robotics / Automation","A B","$2a")+"]\n2a:T1a,A robot arm for factories …more"
half = len(data)//2; bombay = "".join(f"<script>self.__next_f.push([1,{json.dumps(p)}])</script>" for p in (data[:half],data[half:]))
B = sources.iit_bombay(bombay); assert names(B)==["Relsym Solutions Pvt Ltd","Old Robots Pvt Ltd"] and B[0]["facts"]=={"founders":"Souvik Mahapatra, Sahana Mukherjee","year":2026} and B[1]["detail"]=="A robot arm for factories", B
madras = '<article class="company-card"><h2 class="company-name"> <a href="x">InCore Semiconductors</a></h2><p class="company-meta"><span><svg><path/></svg> Chennai</span></p><p class="company-tagline">RISC-V processor IP</p><a class="badge-custom">Semiconductor &amp; VLSI</a><a class="badge-custom">2019</a></article>'
count = '<input name="sector[]" value="5"><span class="filter-pill-count">2</span>'
def shelf(q): return count+madras if "=5" in q and "search" not in q else madras.replace("InCore","Vyoma") if "=5" in q else ""
M = sources.iit_madras(shelf); assert len(M)==2 and M[0]["label"]=="Semiconductor & VLSI" and M[0]["city"]=="Chennai" and M[0]["facts"]["year"]==2019, M; M = M[:1]
K = sources.iit_kanpur('<div title="Indigenous flight controllers for unmanned systems" class="g"><div><h1 class="text-sm font-bold line-clamp-1">Arkin Labs</h1></div></div><div title="Khakhra snacks"><h1 class="line-clamp-1">Snacky</h1></div>')
assert [(k["name"],k["detail"]) for k in K]==[("Arkin Labs","Indigenous flight controllers for unmanned systems"),("Snacky","Khakhra snacks")]
D = sources.iit_delhi('<div class="incubated_company"><h5>Oneqid Technologies</h5><section><a><img></a><p>Identity \ufffd layer using AI</p></section></div>'); assert D[0]["detail"]=="Identity - layer using AI"
R = sources.iit_roorkee('<article class="g"><img alt="x"><div><svg><path/></svg><p>Umarobotics</p><p>Robots &amp;amp; software</p><span>CURRENT</span><span>Technology Hardware</span></div></article>'); assert R[0]["detail"]=="Robots & software" and R[0]["label"]=="Technology Hardware", R
H = sources.iit_hyderabad('<div class="app-download-content"><h2>Acausal Automation</h2><p>Automation</p></div>'); assert names(H)==["Acausal Automation"]
F = sources.iisc_fsid('<div class="row company-item-row"><div class="name"><h5><a>Agnit Semiconductors</a></h5></div><div class="col domain">Semiconductors</div><div class="col description">GaN wafers</div><div class="social-links">x</div></div>'); assert F[0]["label"]=="Semiconductors" and F[0]["detail"]=="GaN wafers", F
A = sources.artpark('<a data-company data-domains="Others"><div style="font-size:17px">Zenteiq</div><div>Models for engineering R&amp;D.</div></a>'); assert names(A)==["Zenteiq"]
box = lambda k,h,i: f'<div class="col-lg-3 wg-prj-media-content--box color-shape {k} "><div><a class="pih" href="https://{h}/"><img src="https://x/u/{i}"></a></div></div>'
I = sources.iim_ahmedabad(box("deep-tech","agnikul.in","Agnikul.jpg")+box("consumer","zouk.co.in","zouk.jpg")+box("deep-tech","dashamlabs.com","dasham-labs-Events-Intern.png"), describe=lambda u:"Rockets"); assert names(I)==["Agnikul Cosmos","Dasham Labs"], names(I)
L = sources.iim_calcutta(['<div class="mentor-list"><h2><strong><a>CoRover</a></strong></h2><p><strong>Sector: </strong><span class="label label-default">IT &amp; ITES</span></p><p><strong>Executive Summary: </strong>Conversational AI <a>more</a></p></div>']); assert L[0]["detail"]=="Conversational AI", L
Y = sources.y_combinator(['<li class="my-2 flex"><a><span class="text-2xl">Kaju</span><span>S2026</span><span>•</span><span>Active</span><span>•</span><span>3<!-- --> employees</span><span>•</span><span>Bengaluru</span><div>Kaju is your proactive personal assistant</div><div>ai</div><div>consumer</div></a></li>']); assert Y[0]["facts"]["year"]==2026 and Y[0]["facts"]["staff"]==3 and Y[0]["label"]=="ai, consumer", Y
N = sources.antler('<article class="company_wrap"><h3>Adaptive</h3><p><span>A cybersecurity platform</span></p><ul><li>India</li><li>Enterprise Software &amp; SaaS</li><li>2023</li></ul></article><article class="company_wrap"><h3>Nope</h3><li>Sweden</li></article>'); assert names(N)==["Adaptive"] and N[0]["facts"]["year"]==2023
srec = lambda n,ind,about: dict(name_of_entity=n,Industry=ind,Sector="",about_startup=about,state_name="Haryana",city_name="Gurugram",website_url="https://x-"+key(n)+".in",linkedin_link="")
S = sources.seed_fund(json.dumps({"data":[srec("BLURGS INNOVATIONS PRIVATE LIMITED","Aeronautics Aerospace & Defence","Ship tracking"),srec("Sweet Bakes","Food & Beverages","Cakes")]}))
G = sources.chip_scheme("<tr><td>1</td><td>Vicharak Computers Pvt. Ltd.</td><td>KARNATAKA</td><td>Bengaluru</td></tr>"); assert len(G)==1
def xlsx(rows):
    b = io.BytesIO(); z = zipfile.ZipFile(b,"w"); X="ABCDEF"
    z.writestr("xl/worksheets/sheet1.xml",'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+"".join(f'<row r="{i}">'+"".join(f'<c r="{X[j]}{i}" t="inlineStr"><is><t>{v}</t></is></c>' for j,v in enumerate(r))+"</row>" for i,r in enumerate(rows,1))+"</sheetData></worksheet>"); z.close(); return b.getvalue()
X = xlsx([["CIN","COMPANY NAME"],["U72100PN2026PTC111111","PRAHAAN PHOTONICS PRIVATE LIMITED"],["U62013KA2026PTC333333","AIRA FOODS PRIVATE LIMITED"]])
# ---- the whole run
base = pathlib.Path(tempfile.mkdtemp()); (base/"manual.csv").write_text((ROOT/"manual.csv").read_text()); (base/"inbox").mkdir(); (base/"inbox"/"nov.xlsx").write_bytes(X)
stories = json.dumps({"stories":[dict(category="semiconductors" if "chip" in t else "robotics",title=t,url="https://thedeeptech.in/x",publishedAt="2026-12-01T0") for t in T]})
news = sources.deeptech_news(stories)
live = {"IIT Bombay":lambda:B,"IIT Madras":lambda:M,"IIM Ahmedabad":lambda:I,"Seed Fund portal":lambda:S,"DeepTech India news":lambda:news,"Y Combinator":lambda:Y}
rows, notes, p = run.main(base, live, "2026-12-26", ""); by = {r["name"]:r for r in rows}; page = p.read_text()
assert by["Relsym Solutions"]["founders"].startswith("Souvik") and by["Relsym Solutions"]["group"]=="Early"
assert len(by["Relsym Solutions"]["sources"])==2 and "Relsym" not in by       # one company, two spellings
assert by["Old Robots"]["group"]==by["Garuda Aerospace"]["group"]=="Older or later stage" and by["PRAHAAN PHOTONICS"]["year"]==2026
assert len(by["InCore Semiconductors"]["sources"])==2 and by["BLURGS INNOVATIONS"]["order"] and "Sweet Bakes" not in by and "Kaju" not in by
assert "first run" in page and "Sweet Bakes" in (base/"reports"/"left-out.csv").read_text(encoding="utf-8-sig") and not notes, notes
(base/"decisions.csv").write_text("company,yes or no,why\nInCore Semiconductors,no,too late\n")
def broken(): raise fetch.FetchError("404")
more = M+[dict(M[0],name="Brand New Robots",label="Robotics")]
rows2, notes2, p2 = run.main(base, dict(live,**{"IIT Madras":lambda:more,"IIT Bombay":broken}), "2027-01-02", "")
assert "1 new startups" in p2.read_text() and any("IIT Bombay could not be read" in n for n in notes2) and {r["name"]:r for r in rows2}["InCore Semiconductors"]["group"]=="Decided"
assert fetch.domain("www.Agnikul.in/about")=="agnikul.in" and fetch.domain("https://linkedin.com/x")=="" and key("Blurgs Pvt. Ltd.")=="blurgs"
print("ALL PASSED"); (pathlib.Path(tempfile.gettempdir())/"report.html").write_text(page, encoding="utf-8")
