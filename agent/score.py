"""The rules. Every point comes with a reason, so you can disagree with it."""
import json
from collections import defaultdict
RULES = {"core_sector":3,"other_sector":1,"extra_source":2,"customer_order":3,"launched":1,"trials":1,"recent_seed_news":2,"serial_founder":2}
CORE = {"Chips","Robotics","Defence and space","Security","Quantum","AI","Enterprise software"}
TOO_BIG_USD_M = 15
def learned(c):
    """Your yes and no choices move a sector or source up or down by at most 2, after 3 choices about it."""
    t = defaultdict(list)
    for r in c.execute("select distinct s.company_id, s.sector, s.source, d.choice from decision d join sighting s on s.company_id=d.company_id"):
        v = 1 if r["choice"]=="yes" else -1
        t[("sector",r["sector"],)] .append((r["company_id"],v)); t[("source",r["source"])].append((r["company_id"],v))
    out = {}
    for k, vs in t.items():
        vs = list(dict(vs).values())
        if len(vs) >= 3: out[k] = max(-2, min(2, round(2*sum(vs)/len(vs))))
    return out
def score_all(c, today):
    adj = learned(c); sights = defaultdict(list)
    for s in c.execute("select * from sighting"): sights[s["company_id"]].append(s)
    dirs = defaultdict(set); boards = defaultdict(set)
    for d in c.execute("select * from director"):
        dirs[d["company_id"]].add(d["name"])
        if d["din"]: boards[d["din"]].add(d["company_id"])
    serial = {cid for cids in boards.values() if len(cids)>1 for cid in cids}
    decided = {r["company_id"]:r["choice"] for r in c.execute("select * from decision")}
    loose = defaultdict(set)
    comps = c.execute("select * from company").fetchall()
    for r in comps:
        if r["loose"]: loose[r["loose"]].add(r["name"])
    out = []
    for r in comps:
        ss = sights[r["id"]]
        if not ss: continue
        pts, why = 0, []
        def add(n, text):
            nonlocal pts
            if n: pts += n; why.append(f"{n:+d} {text}")
        sectors = {s["sector"] for s in ss}; srcs = sorted({s["source"] for s in ss}); facts = [json.loads(s["facts"] or "{}") for s in ss]
        core = sectors & CORE
        add(RULES["core_sector"] if core else RULES["other_sector"], "sector is "+(sorted(core) or sorted(sectors))[0])
        if len(srcs) > 1: add(min(4,(len(srcs)-1)*RULES["extra_source"]), f"on {len(srcs)} separate lists")
        order = any(f.get("order") for f in facts)
        if order: add(RULES["customer_order"], "a government buyer has ordered from it")
        launched = any(f.get("launched") for f in facts)
        if launched: add(RULES["launched"], "says its product is on the market")
        elif any(f.get("trials") for f in facts): add(RULES["trials"], "says its field trials are done")
        money = [f for f in facts if f.get("date")]
        big = max((f.get("usd_m") or 0 for f in money), default=0)
        late = big > TOO_BIG_USD_M or any(f.get("stage","") in {"series b","series c","series d","series e","series f"} for f in money)
        recent = [f for f in money if f["date"][:4] >= str(int(today[:4])-1)]
        if recent and not late: add(RULES["recent_seed_news"], "raised a small round recently")
        if r["id"] in serial: add(RULES["serial_founder"], "a founder is on the board of another company here")
        for s in sectors: add(adj.get(("sector",s),0), f"your past choices on {s}")
        for s in srcs: add(adj.get(("source",s),0), f"your past choices from {s}")
        only_new = set(srcs) == {"New registrations"}
        group = "Decided" if r["id"] in decided else "Probably too late" if late else "Ready to pitch" if (order or launched or recent) else "Watch early"
        out.append(dict(id=r["id"], name=r["name"], group=group, score=pts, why=why, sources=srcs, sector=(sorted(core) or sorted(sectors))[0],
            place=", ".join(x for x in (r["city"],r["state"]) if x), first_seen=r["first_seen"], website=r["website"] or "",
            directors=sorted(dirs[r["id"]]), detail=max((s["detail"] or "" for s in ss), key=len), link=ss[-1]["link"], new_reg=only_new,
            maybe=sorted(loose[r["loose"]]-{r["name"]}) if r["loose"] else [], choice=decided.get(r["id"],"")))
    return sorted(out, key=lambda x:(-x["score"], -len(x["sources"]), x["name"].lower()))
