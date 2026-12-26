#!/usr/bin/env python3
"""Runs the whole agent once. Start it with   python3 run.py"""
import csv, datetime, json, pathlib, sys, traceback
from agent import db, directors, fetch, report, score, sources
from agent.names import key
HERE = pathlib.Path(__file__).resolve().parent
MAX_USD_A_MONTH = 3.0; USD_PER_COMPANY = 0.004
LIVE = {"Seed Fund portal":sources.seed_fund,"Chip design scheme":sources.chip_scheme,"ARTPARK":sources.artpark,"DeepTech India news":sources.deeptech_news}
def save(c, today, source, items):
    for i in items:
        cid = db.upsert(c, today, i["name"], **{k:i.get(k) for k in ("cin","city","state","website","linkedin","founded")})
        if cid: db.sight(c, today, cid, i.get("source") or source, i["sector"], i["detail"], i["link"], json.dumps(i["facts"]))
def main(base=HERE, live=LIVE, today=None, token=None):
    today = today or datetime.date.today().isoformat()
    for d in ("inbox","reports"): (base/d).mkdir(exist_ok=True)
    c = db.open_db(base/"companies.db"); health, notes = [], []
    last = c.execute("select v from meta where k='last_run'").fetchone(); last = last["v"] if last else None
    for name, fn in live.items():
        good = c.execute("select count from run where source=? and ok=1 order by rowid desc limit 1",(name,)).fetchone()
        try:
            items = fn(); n = len(items); bad = n == 0 or (good and n < good["count"]*0.6)
            msg = f"{name} gave {n} companies" + (f", but last time it gave {good['count'] if good else 'some'}. The site may have changed." if bad else ".")
            if n: save(c, today, name, items)
        except Exception as ex:
            n, bad, msg = 0, True, f"{name} did not work this time. {type(ex).__name__}, {str(ex)[:160]}"
        c.execute("insert into run values(?,?,?,?,?)",(name,today,n,0 if bad else 1,msg)); health.append(msg)
        if bad: notes.append(msg)
        c.commit()
    if (base/"manual.csv").exists():
        items = sources.manual(base/"manual.csv"); save(c, today, "Added by hand", items); health.append(f"Your own list has {len(items)} companies.")
    for f in sorted((base/"inbox").glob("*.xlsx")):
        if c.execute("select 1 from done where what=?",(f.name,)).fetchone(): continue
        try:
            items, total = sources.registrations(f.read_bytes())
            if not total: raise ValueError("no company table found in the file")
            save(c, today, "New registrations", items); c.execute("insert into done values(?,?)",(f.name,today))
            c.execute("insert into run values('New registrations',?,?,1,?)",(today,len(items),f.name)); health.append(f"{f.name} had {total} registrations, and {len(items)} looked like deep tech.")
        except Exception as ex: notes.append(f"I could not read {f.name}. {str(ex)[:160]}")
    r = c.execute("select max(at) m from run where source='New registrations'").fetchone()["m"]
    if not r or r[:7] < today[:7]: notes.append("This month's new registrations file is not in the inbox folder yet.")
    c.commit()
    token = token if token is not None else fetch.secret("apify-token")
    want = c.execute("select id,cin from company where cin!='' and id not in (select company_id from director) and 'dir:'||cin not in (select what from done) order by id desc").fetchall()
    spent = float((c.execute("select v from meta where k=?",("usd:"+today[:7],)).fetchone() or {"v":0})["v"])
    room = int(round((MAX_USD_A_MONTH-spent)/USD_PER_COMPANY)); want = want[:min(100,max(room,0))]
    if want and not token: notes.append("Founder names are off, because there is no Apify key saved yet.")
    elif want:
        try:
            cost = len(want)*USD_PER_COMPANY; got = directors.lookup([w["cin"] for w in want], token, round(cost+0.05,2)); by = {w["cin"]:w["id"] for w in want}; n = 0
            c.execute("insert into meta values(?,?) on conflict(k) do update set v=excluded.v",("usd:"+today[:7],str(spent+cost)))
            for cin, ds in directors.parse(got):
                if cin in by:
                    n += 1; c.execute("insert or ignore into done values(?,?)",("dir:"+cin,today))
                    for nm, din in ds: c.execute("insert or ignore into director values(?,?,?)",(by[cin],nm,din))
            health.append(f"Founder names found for {n} of {len(want)} new companies.")
        except Exception as ex: notes.append(f"The founder lookup did not work. {str(ex)[:200]}")
    if (base/"decisions.csv").exists():
        with open(base/"decisions.csv",newline="",encoding="utf-8-sig") as f:
            for d in csv.DictReader(f):
                ch = (d.get("yes or no") or "").strip().lower(); nm = (d.get("company") or "").strip()
                if ch not in ("yes","no") or not nm: continue
                row = c.execute("select id from company where key=?",(key(nm),)).fetchone()
                if row: c.execute("insert into decision values(?,?,?,?) on conflict(company_id) do update set choice=excluded.choice, reason=excluded.reason",(row["id"],ch,d.get("why") or "",today))
                else: notes.append(f"I could not find {nm} from your decisions file. Check the spelling.")
    rows = score.score_all(c, today); prev = last if last != today else (c.execute("select v from meta where k='prev_run'").fetchone() or {"v":None})["v"]
    since = (datetime.date.fromisoformat(prev)+datetime.timedelta(days=1)).isoformat() if prev else None
    path = report.write(base/"reports", today, rows, health, notes, since)
    if last != today:
        for k,v in (("prev_run",last),("last_run",today)):
            if v: c.execute("insert into meta values(?,?) on conflict(k) do update set v=excluded.v",(k,v))
    c.commit(); print(f"{len(rows)} companies saved. Report is at {path}")
    for n in notes: print("Note.", n)
    return rows, notes, path
if __name__ == "__main__": main()
