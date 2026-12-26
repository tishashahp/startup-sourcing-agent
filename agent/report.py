import csv, html
from urllib.parse import quote
e = html.escape
CSS = "body{font:16px/1.5 -apple-system,sans-serif;max-width:900px;margin:32px auto;padding:0 20px;color:#1d2b28}h1{font-size:26px}h2{font-size:20px;margin-top:36px}article{border-top:1px solid #d5ddda;padding:14px 0}h3{margin:0;font-size:17px}p{margin:4px 0}.m{color:#5a6b66;font-size:14px}.w{background:#fff3d6;padding:10px 14px;border-radius:6px}a{color:#0b6b57}"
def li(n): return "https://www.linkedin.com/search/results/people/?keywords="+quote(n)
def card(x):
    o = [f"<article><h3>{e(x['name'])}, {x['score']} points</h3><p>{e(x['detail'])}</p>",
         f"<p class=m>{e(' · '.join(filter(None,[x['sector'],x['place'],'Seen on '+', '.join(x['sources'])])))}</p>", f"<p class=m>Why {e(', '.join(x['why']))}</p>"]
    who = x["directors"]
    if who: o.append("<p>Founders on record "+", ".join(f"<a href='{e(li(n+' '+x['name']))}'>{e(n)}</a>" for n in who)+"</p>")
    else: o.append(f"<p><a href='{e(li(x['name']+' founder'))}'>Look up the founders on LinkedIn</a></p>")
    if x["maybe"]: o.append(f"<p class=m>Could be the same company as {e(', '.join(x['maybe'][:3]))}. Please check.</p>")
    if x["website"].startswith("http"): o.append(f"<p><a href='{e(x['website'])}'>Website</a></p>")
    return "".join(o)+"</article>"
def write(folder, today, rows, health, notes, new_since, top=5):
    live = [r for r in rows if r["group"] in ("Ready to pitch","Watch early")]
    fresh = [r for r in live if new_since and r["first_seen"] >= new_since]
    parts = [f"<!doctype html><meta charset=utf-8><title>Startup sourcing {today}</title><style>{CSS}</style><h1>Startup sourcing, {today}</h1>"]
    if notes: parts.append("<div class=w>"+"".join(f"<p>{e(n)}</p>" for n in notes)+"</div>")
    for g in ("Ready to pitch","Watch early"):
        parts.append(f"<h2>{g}, top {top}</h2>"+("".join(card(r) for r in [r for r in live if r['group']==g][:top]) or "<p>None this time.</p>"))
    parts.append(f"<h2>New since the last run</h2>"+(("<p>"+str(len(fresh))+" new companies.</p>"+"".join(card(r) for r in fresh[:15])) if new_since else "<p>This is the first run, so everything is new. Next time only new companies show here.</p>"))
    parts.append("<h2>Did every source work?</h2>"+"".join(f"<p>{e(h)}</p>" for h in health))
    (folder/f"report-{today}.html").write_text("".join(parts), encoding="utf-8")
    with open(folder/"all-companies.csv","w",newline="",encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["Company","Group","Score","Why","Sector","Place","Seen on","Founders on record","First seen","Website","Your choice"])
        for r in rows: w.writerow([r["name"],r["group"],r["score"],", ".join(r["why"]),r["sector"],r["place"],", ".join(r["sources"]),", ".join(r["directors"]),r["first_seen"],r["website"],r["choice"]])
    return folder/f"report-{today}.html"
