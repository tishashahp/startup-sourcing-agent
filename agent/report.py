import csv, html
from collections import Counter
from urllib.parse import quote
e = lambda s: html.escape(str(s or ""))
CSS = """body{font:15px/1.5 Cambria,Georgia,serif;max-width:1180px;margin:32px auto;padding:0 20px;color:#1d2b28;background:#fff}h1{font-size:27px;margin:0 0 4px}h2{font-size:20px;margin:34px 0 8px}
p{margin:4px 0}.m{color:#5a6b66}.w{background:#fff3d6;padding:10px 14px;border-radius:6px;margin:14px 0}a{color:#0b6b57}table{border-collapse:collapse;width:100%}th,td{text-align:left;vertical-align:top;padding:9px 10px;border-bottom:1px solid #dde4e1}
th{position:sticky;top:0;background:#eef4f1}td:first-child{font-weight:bold;min-width:140px}input,select{font:inherit;padding:7px 10px;border:1px solid #b9c6c1;border-radius:6px;margin:8px 8px 12px 0}"""
JS = """const q=document.getElementById('q'),s=document.getElementById('s'),f=document.getElementById('f'),n=document.getElementById('n'),R=[...document.querySelectorAll('tbody.list tr')];
function go(){let k=0;for(const r of R){const ok=(!s.value||r.dataset.s===s.value)&&(!f.value||r.dataset.f.split('|').includes(f.value))&&r.textContent.toLowerCase().includes(q.value.toLowerCase());r.hidden=!ok;k+=ok}n.textContent=k+' startups shown'}
for(const x of[q,s,f])x.addEventListener('input',go);go()"""
def web(u): return u if u.startswith("http") else "https://"+u
def row(x):
    who = e(x["founders"]) or f"<a href='https://www.linkedin.com/search/results/people/?keywords={quote(x['name']+' founder')}'>Look up</a>"
    name = f"<a href='{e(web(x['website']))}'>{e(x['name'])}</a>" if x["website"] else e(x["name"])
    extra = ("<br><span class=m>A government buyer has ordered from it.</span>" if x["order"] else "")+(f"<br><span class=m>May be the same as {e(', '.join(x['maybe'][:2]))}</span>" if x["maybe"] else "")
    return f"<tr data-s='{e(x['sector'])}' data-f='{e('|'.join(x['sources']))}'><td>{name}</td><td>{e(x['detail'][:260])}{extra}</td><td>{e(x['sector'])}</td><td>{who}</td><td>{e(x['year'])}</td><td>{e(', '.join(x['sources']))}</td></tr>"
HEAD = "<thead><tr><th>Startup</th><th>What it does</th><th>Sector</th><th>Founders</th><th>Year</th><th>Found on</th></tr></thead>"
def write(folder, today, rows, counts, left, notes, new_since):
    early = [r for r in rows if r["group"] == "Early"]; late = [r for r in rows if r["group"] == "Older or later stage"]
    fresh = [r for r in early if new_since and r["first_seen"] >= new_since]
    pick = lambda i, label, vals: f"<select id={i}><option value=''>{label}</option>"+"".join(f"<option>{e(v)}</option>" for v in vals)+"</select>"
    P = [f"<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Deep tech startups, {today}</title><style>{CSS}</style><h1>Deep tech startups in India</h1>",
         f"<p class=m>{today}. {sum(x[1] for x in counts):,} listings read from {len(counts)} sources. {len(early)} early startups after the deep tech filter. {len(late)} older or later stage ones are kept apart.</p>"]
    if notes: P.append("<div class=w>"+"".join(f"<p>{e(n)}</p>" for n in notes)+"</div>")
    P.append("<h2>New since the last run</h2>"+(f"<p>{len(fresh)} new startups.</p>"+(f"<table>{HEAD}<tbody>"+"".join(map(row, fresh[:30]))+"</tbody></table>" if fresh else "") if new_since else "<p>This is the first run. From the next one, only new startups show here.</p>"))
    P.append("<h2>All early startups</h2><input id=q placeholder='Search'>"+pick("s","All sectors",[k for k,_ in Counter(r["sector"] for r in early).most_common()])+pick("f","All sources",sorted({s for r in early for s in r["sources"]}))+f"<p id=n class=m></p><table>{HEAD}<tbody class=list>"+"".join(map(row, early))+"</tbody></table>")
    P.append("<h2>What each source gave</h2><table><thead><tr><th>Source</th><th>Listed</th><th>Deep tech</th><th>Note</th></tr></thead><tbody>"+"".join(f"<tr><td>{e(a)}</td><td>{b:,}</td><td>{k:,}</td><td>{e(m)}</td></tr>" for a,b,k,m in counts)+"</tbody></table>")
    P.append("<p>Left out as "+", ".join(f"{e(k)} {v:,}" for k,v in Counter(x[2] for x in left).most_common())+". The full list is in left-out.csv.</p>"+f"<script>{JS}</script></html>")
    path = folder/f"report-{today}.html"; path.write_text("".join(P), encoding="utf-8")
    with open(folder/"startups.csv","w",newline="",encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["Startup","What it does","Sector","Founders","Year","Found on","Place","Website","Group","Why not early","Government order","First seen","My choice"])
        for r in rows: w.writerow([r["name"],r["detail"],r["sector"],r["founders"],r["year"] or "",", ".join(r["sources"]),r["place"],r["website"],r["group"],r["late"],"yes" if r["order"] else "",r["first_seen"],r["choice"]])
    with open(folder/"left-out.csv","w",newline="",encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["Startup","Source","Left out as","Sector on the source","What it does"]); w.writerows(left)
    return path
