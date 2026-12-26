"""Puts everything known about a company in one row, and separates early startups from older and later ones."""
import json
from collections import Counter, defaultdict
OLDER_THAN_YEARS = 8; TOO_BIG_USD_M = 15; TOO_BIG_VALUATION_USD_M = 100; TOO_MANY_STAFF = 200
LATER = {"series b","series c","series d","series e","series f","pre-ipo"}
def later(facts, year, now):
    """The reason a company is no longer early, or an empty answer."""
    if any(f.get("public") for f in facts): return "listed on the stock market"
    if any(f.get("acquired") for f in facts): return "acquired or closed"
    if any(f.get("stage") in LATER for f in facts): return "past Series A"
    if any((f.get("usd_m") or 0) > TOO_BIG_USD_M for f in facts): return f"raised more than ${TOO_BIG_USD_M} million"
    if any((f.get("valuation_m") or 0) > TOO_BIG_VALUATION_USD_M for f in facts): return f"valued above ${TOO_BIG_VALUATION_USD_M} million"
    if any((f.get("staff") or 0) > TOO_MANY_STAFF for f in facts): return f"more than {TOO_MANY_STAFF} people"
    if year and now - year > OLDER_THAN_YEARS: return f"on a list since {year}"
    return ""
def build(c, today):
    sights, dirs, loose, out = defaultdict(list), defaultdict(set), defaultdict(set), []
    for s in c.execute("select * from sighting"): sights[s["company_id"]].append(s)
    for d in c.execute("select * from director"): dirs[d["company_id"]].add(d["name"])
    decided = {r["company_id"]:r["choice"] for r in c.execute("select * from decision")}
    comps = c.execute("select * from company").fetchall()
    for r in comps:
        if r["loose"]: loose[r["loose"]].add(r["name"])
    for r in comps:
        ss = sights[r["id"]]
        if not ss: continue
        facts = [json.loads(s["facts"] or "{}") for s in ss]; count = Counter(s["sector"] for s in ss)
        year = min((f["year"] for f in facts if f.get("year")), default=None); late = later(facts, year, int(today[:4]))
        news = max((f["date"] for f in facts if f.get("date")), default="")
        founders = next((f["founders"] for f in facts if f.get("founders")), "") or ", ".join(sorted(dirs[r["id"]]))
        plain = [s for s in ss if not json.loads(s["facts"] or "{}").get("date")] or ss            # a description beats a headline
        out.append(dict(id=r["id"], name=r["name"], sector=count.most_common(1)[0][0], detail=max((s["detail"] or "" for s in plain), key=len), founders=founders, year=year,
            sources=sorted({s["source"] for s in ss}), place=", ".join(x for x in (r["city"],r["state"]) if x), website=r["website"] or "", link=ss[-1]["link"], order=any(f.get("order") for f in facts),
            news=news, late=late, group="Decided" if r["id"] in decided else "Older or later stage" if late else "Early", choice=decided.get(r["id"],""), first_seen=r["first_seen"],
            maybe=sorted(loose[r["loose"]]-{r["name"]}) if r["loose"] else []))
    return sorted(out, key=lambda x:(-len(x["sources"]), -(x["year"] or 0), x["name"].lower()))
