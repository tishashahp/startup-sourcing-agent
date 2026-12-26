import csv, io, json, pathlib, sys, tempfile, zipfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import run
from agent import sources, directors, fetch
from agent.names import key, loose
T = {"Epicure Robotics raises $1 million led by Anicut Capital and Capital-A to scale robotic kiosks that make fresh smoothies on demand":"Epicure Robotics",
"Unmannd raises ₹47.65 crore seed round led by Accel to build high-altitude cargo drones and counter-drone interceptors":"Unmannd",
"Hylan Power One raises ₹10 crore led by YourNest to take CSIR-NAL's reversible solid oxide cells to a 5 kW prototype":"Hylan Power One",
"Aktoria Robotics raises $6 million led by Accel to run robot operators out of Noida and sell real-world training data":"Aktoria Robotics",
"IIT Madras spin-out InCore Semiconductors raises a Series A from ENRISSION and Peak XV to build RISC-V and edge AI chip IP":"InCore Semiconductors",
"SpaceRelays raises ₹8.58 crore led by Campus Fund to build chip-scale laser terminals for satellites":"SpaceRelays",
"ASTRM Intelligence Labs raises $8.3 million led by Elevation Capital to build an AI battlefield operating system for India":"ASTRM Intelligence Labs",
"VyomIC raises $11.5 million led by Rainmatter to build a jam-resistant Indian satellite navigation constellation in low Earth orbit":"VyomIC",
"IIT Bombay spin-out Relsym raises a seed round led by Ideaspring Capital to predict how chips age before they fail":"Relsym",
"QpiAI raises ₹50 crore in convertible debentures led by Pennives Venture as it works towards a 64-qubit system":"QpiAI",
"Raphe mPhibr reportedly raises ₹175 crore at a $2.3 billion valuation to fund next-generation drones and engines":"Raphe mPhibr",
"AtomCrest raises ₹10 crore pre-seed led by Speciale Invest to take cold-plasma material inspection from an IPR lab to the factory floor":"AtomCrest",
"Gruhas leads ₹20 crore seed round in Hyderabad's ARKLE Energy to scale vanadium flow batteries tenfold and install a system at DRDO":"ARKLE Energy",
"RTP Global leads Isomorph's $3.5 million seed round to govern employee-built apps and AI agents inside company clouds":"Isomorph",
"YourNest makes the first bet from its new deep-tech fund, backing Jodhpur's GroKalp H2CNT to make battery-grade carbon nanotubes from methane":"GroKalp H2CNT",
"Blume Ventures closes its fifth fund at ₹2,400 crore with the RDI Fund and SIDBI leading its Indian investors":None,
"Artha Venture Fund II closes at ₹619 crore, 24% above target, with 60% earmarked for deep tech, space and applied AI":None,
"IIT Bombay, IIT Madras and IIT Kanpur set up their own deep-tech VC funds, together targeting ₹1,450 crore":None,
"Indian deep tech raises a record $3.1 billion in 2026 as rounds fall 42% and money pools in fewer, bigger deals, Tracxn finds":None,
"IIT Delhi's FITT says its start-ups raised over $120 million since April 2025 as a record 13 professors launch deep-tech spin-offs":None,
"Jitendra Singh says ₹2,000 crore of the RDI Fund has gone out through TDB and ₹1,000 crore through BIRAC":None,
"YourNest launches a ₹1,500 crore hardware-only deep-tech fund as Mela Ventures makes a ₹440 crore first close":None}
bad = []
for t, want in T.items():
    p = sources.parse_title(t); got = p and p["name"]
    if got != want: bad.append((got, want))
print("headlines", len(T)-len(bad), "of", len(T), bad)
card = '<a data-company data-programme-of="Startups" data-domains="Others" href="/stories/zenteiq"><div><img></div><div><div style="font-weight:700;font-size:17px;color:x">Zenteiq</div><div style="a">Models for engineering R&amp;D.</div></div></a><a data-company data-programme-of="Startups" data-domains="Advanced Manufacturing · Defence &amp; Aerospace"><div style="font-size:17px">Yaanendriya</div><div>Indian sensor manufacturer.</div></a>'
A = sources.artpark(card); assert [a["name"] for a in A]==["Zenteiq","Yaanendriya"] and A[1]["sector"]=="Defence and space"
tbl = "<table><tr><th>S.NO.</th></tr>"+"".join(f"<tr><td>{i}</td><td>{n}</td><td>KARNATAKA</td><td>Bengaluru Urban</td><td>x</td></tr>" for i,n in enumerate(["Vicharak Computers Pvt. Ltd.","PrimeSOC Technologies LLP"],1))+"</table>"
C = sources.chip_scheme(tbl); assert len(C)==2
rec = lambda n,ind,**k: dict(dict(name_of_entity=n,Industry=ind,Sector="NLP",state_name="Haryana",city_name="Gurugram",website_url="https://x.in",linkedin_link="",noofemployee="8",angel_funding="0",vc_funding="",fieldtrials="Completed",marketlaunch="In-Progress"),**k)
S = sources.seed_fund(json.dumps({"result":1,"data":[rec(" BLURGS INNOVATIONS PRIVATE LIMITED","Aeronautics Aerospace & Defence"),rec("Sweet Bakes","Food & Beverages"),rec("Vicharak Computers Private Limited","Technology Hardware",marketlaunch="Completed Pre-SISFS")]})); assert len(S)==2
def xlsx(rows):
    b = io.BytesIO(); z = zipfile.ZipFile(b,"w"); L="ABCDEF"
    z.writestr("xl/worksheets/sheet1.xml",'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+"".join(f'<row r="{i}">'+"".join(f'<c r="{L[j]}{i}" t="inlineStr"><is><t>{v}</t></is></c>' for j,v in enumerate(r))+"</row>" for i,r in enumerate(rows,1))+"</sheetData></worksheet>"); z.close(); return b.getvalue()
X = xlsx([["Registered in November"],["CIN","COMPANY NAME","DATE"],["U72100PN2026PTC111111","PRAHAAN PHOTONICS PRIVATE LIMITED","1"],["U26109TS2026PTC222222","TARA AUTONOMOUS ROBOTICS SOLUTIONS PRIVATE LIMITED","1"],["U62013KA2026PTC333333","AIRA FOODS PRIVATE LIMITED","1"],["U80100KA2026PTC333333","ROBOTICS ACADEMY PRIVATE LIMITED","1"],["U46900KA2026PTC3","SILICON TRADERS","1"]])
R, tot = sources.registrations(X); print("registrations", tot, [r["name"] for r in R]); assert tot==5 and len(R)==2
assert key("Blurgs Innovations Private Limited")==key("BLURGS INNOVATIONS PVT. LTD.") and loose("Blurgs AI")==loose("Blurgs Innovations")
base = pathlib.Path(tempfile.mkdtemp()); (base/"manual.csv").write_text((pathlib.Path(__file__).parents[1]/"manual.csv").read_text())
(base/"inbox").mkdir(); (base/"inbox"/"nov.xlsx").write_bytes(X)
news = json.dumps({"stories":[dict(category="defencetech",title=t,url="https://thedeeptech.in/article/x",publishedAt="2026-12-01T0") for t in T]})
calls = []
def fake(cins, token, usd):
    calls.append((len(cins),usd)); return [{"cin":c,"directors":[{"name":"A FOUNDER","din":"01"}]} for c in cins]
directors.lookup = fake
live = {"Seed Fund portal":lambda:S,"Chip design scheme":lambda:C,"ARTPARK":lambda:A,"DeepTech India news":lambda:sources.deeptech_news(news)}
rows, notes, p = run.main(base, live, "2026-12-26", "tok"); by = {r["name"]:r for r in rows}
b = by["BLURGS INNOVATIONS"]; print(b["score"], b["group"], b["why"]); assert len(b["sources"])==2 and b["group"]=="Ready to pitch"
assert by["PRAHAAN PHOTONICS"]["group"]=="Watch early" and by["PRAHAAN PHOTONICS"]["directors"]==["A Founder"]
print({r["name"]:(r["group"],r["score"]) for r in rows if r["group"]=="Probably too late"})
assert "first run" in p.read_text()
(base/"decisions.csv").write_text("company,yes or no,why\nBlurgs Innovations,no,too late\nNobody Ltd,yes,x\n")
A2 = A+[dict(A[0],name="Brand New Robots")]
def broken(): raise fetch.FetchError("404")
live2 = dict(live, **{"ARTPARK":lambda:A2,"Chip design scheme":broken,"Seed Fund portal":lambda:S[:1]})
rows2, notes2, p2 = run.main(base, live2, "2027-01-02", "tok"); h = p2.read_text()
print(notes2); assert "1 new companies" in h and "Brand New Robots" in h and len(calls)==1
assert {r["name"]:r for r in rows2}["BLURGS INNOVATIONS"]["group"]=="Decided"
rows3, _, p3 = run.main(base, live2, "2027-01-02", "tok"); assert len(rows3)==len(rows2) and "1 new companies" in p3.read_text()
assert not bad; print("ALL PASSED")
import shutil; shutil.copy(p2, "/tmp/report.html")
