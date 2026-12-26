import sqlite3
from .fetch import domain
from .names import clean, key, loose
SCHEMA = """
create table if not exists company(id integer primary key, key text unique, loose text, name text, cin text,
  city text, state text, website text, linkedin text, first_seen text, domain text);
create table if not exists sighting(company_id int, source text, sector text, detail text, link text, facts text,
  first_seen text, last_seen text, primary key(company_id, source, detail));
create table if not exists director(company_id int, name text, din text, primary key(company_id, name));
create table if not exists run(source text, at text, count int, ok int, note text);
create table if not exists decision(company_id int primary key, choice text, reason text, at text);
create table if not exists done(what text primary key, at text);
create table if not exists meta(k text primary key, v text);
"""
def open_db(path):
    c = sqlite3.connect(path); c.row_factory = sqlite3.Row; c.executescript(SCHEMA); return c
def upsert(c, today, name, **f):
    k = key(name)
    if len(k) < 2: return None
    r = c.execute("select * from company where key=?", (k,)).fetchone()
    site = domain(f.get("website"))
    if not r and site: r = c.execute("select * from company where domain=?", (site,)).fetchone()     # same website, different spelling
    if not r:      # Relsym on one list is Relsym Solutions on another
        l = loose(name); r = c.execute("select * from company where (?!='' and key=?) or (loose!='' and loose=?)", (l, l, k)).fetchone()
    if not r:
        c.execute("insert into company(key,loose,name,first_seen) values(?,?,?,?)", (k, loose(name), clean(name), today))
        r = c.execute("select * from company where key=?", (k,)).fetchone()
    for col in ("cin","city","state","website","linkedin"):
        v = (f.get(col) or "").strip()
        if v and not r[col]: c.execute(f"update company set {col}=? where id=?", (v, r["id"]))
    if site and not r["domain"]: c.execute("update company set domain=? where id=?", (site, r["id"]))
    return r["id"]
def sight(c, today, cid, source, sector="", detail="", link="", facts=""):
    c.execute("""insert into sighting values(?,?,?,?,?,?,?,?) on conflict(company_id,source,detail)
      do update set last_seen=excluded.last_seen, facts=excluded.facts, sector=excluded.sector, link=excluded.link""",
      (cid, source, sector, detail, link, facts, today, today))
