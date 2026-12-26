"""Founder names for newly registered companies, through Apify. The spend per month is capped here."""
from . import fetch
ACTOR = "clearpath~india-company-data"
def lookup(cins, token, max_usd):
    url = f"https://api.apify.com/v2/acts/{ACTOR}/run-sync-get-dataset-items?maxTotalChargeUsd={max_usd}&maxItems={len(cins)}"
    return fetch.post_json(url, {"cins":cins,"maxItems":len(cins),"includeDetails":True,"maxDirectorsPerCompany":10}, token)
def parse(items):
    for it in items:
        ds = [(d.get("name","").strip().title(), str(d.get("din") or "")) for d in it.get("directors") or [] if d.get("name")]
        if it.get("cin") and ds: yield it["cin"], ds
