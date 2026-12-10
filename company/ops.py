#!/usr/bin/env python3
"""Durable local mission ledger. No external execution; evidence is recorded, not authenticated."""
import argparse
import json
import re
import sqlite3
from datetime import datetime, timezone

KINDS={"test","deployment","recovery","security","benchmark","customer"}
REQUIRED={"test","deployment","recovery","security","benchmark"}
def now(): return datetime.now(timezone.utc).isoformat()
def connect(path):
    db=sqlite3.connect(path,timeout=10,isolation_level=None)
    db.row_factory=sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS mission(id TEXT PRIMARY KEY, product TEXT NOT NULL, owner TEXT NOT NULL, acceptance TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('open','review','closed')), revision TEXT);
    CREATE TABLE IF NOT EXISTS evidence(id INTEGER PRIMARY KEY, mission TEXT NOT NULL REFERENCES mission(id), revision TEXT NOT NULL, kind TEXT NOT NULL, reference TEXT NOT NULL, reviewer TEXT NOT NULL, created TEXT NOT NULL, UNIQUE(mission,revision,kind,reference));
    CREATE TABLE IF NOT EXISTS event(seq INTEGER PRIMARY KEY, mission TEXT NOT NULL REFERENCES mission(id), action TEXT NOT NULL, actor TEXT NOT NULL, detail TEXT NOT NULL, created TEXT NOT NULL);
    """)
    return db
def field(value):
    if not isinstance(value,str) or not value.strip() or len(value)>2000: raise ValueError("invalid field")
    return value.strip()
def revision(value):
    if not isinstance(value,str) or not re.fullmatch(r"[0-9a-f]{40}",value): raise ValueError("exact Git SHA required")
    return value
def event(db,mid,action,actor,detail):
    db.execute("INSERT INTO event(mission,action,actor,detail,created) VALUES(?,?,?,?,?)",(mid,action,field(actor),json.dumps(detail,sort_keys=True),now()))
def atomic(db,fn):
    db.execute("BEGIN IMMEDIATE")
    try:
        result=fn()
        db.execute("COMMIT")
        return result
    except BaseException:
        db.execute("ROLLBACK")
        raise
def get(db,mid):
    r=db.execute("SELECT * FROM mission WHERE id=?",(mid,)).fetchone()
    if r is None: raise ValueError("unknown mission")
    return r
def create(db,mid,product,owner,acceptance):
    def run():
        db.execute("INSERT INTO mission VALUES(?,?,?,?, 'open',NULL)",tuple(map(field,(mid,product,owner,acceptance))))
        event(db,mid,"created",owner,{"acceptance":acceptance})
    return atomic(db,run)
def submit(db,mid,actor,sha):
    sha=revision(sha)
    def run():
        m=get(db,mid)
        if actor!=m["owner"] or m["state"]=="closed": raise ValueError("not owner or closed")
        db.execute("UPDATE mission SET state='review',revision=? WHERE id=?",(sha,mid))
        event(db,mid,"submitted",actor,{"revision":sha})
    return atomic(db,run)
def attest(db,mid,actor,sha,kind,reference):
    sha=revision(sha)
    if kind not in KINDS: raise ValueError("unknown evidence kind")
    def run():
        m=get(db,mid)
        if m["state"]!="review" or sha!=m["revision"]: raise ValueError("stale or unsubmitted revision")
        if actor==m["owner"]: raise ValueError("owner cannot self-attest")
        db.execute("INSERT INTO evidence(mission,revision,kind,reference,reviewer,created) VALUES(?,?,?,?,?,?)",(mid,sha,kind,field(reference),field(actor),now()))
        event(db,mid,"attested",actor,{"revision":sha,"kind":kind,"reference":reference})
    return atomic(db,run)
def gaps(db,mid):
    m=get(db,mid)
    rows=db.execute("SELECT kind FROM evidence WHERE mission=? AND revision=?",(mid,m["revision"])).fetchall()
    return sorted(REQUIRED-{r["kind"] for r in rows})
def close(db,mid,actor,sha):
    sha=revision(sha)
    def run():
        m=get(db,mid)
        if actor==m["owner"] or m["state"]!="review" or m["revision"]!=sha: raise ValueError("invalid reviewer or revision")
        missing=gaps(db,mid)
        if missing: raise ValueError("missing evidence: "+",".join(missing))
        db.execute("UPDATE mission SET state='closed' WHERE id=?",(mid,))
        event(db,mid,"closed",actor,{"revision":sha,"boundary":"local recorded evidence only"})
    return atomic(db,run)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--db",required=True);s=p.add_subparsers(dest="cmd",required=True)
    for cmd,args in {"init":[],"create":["mid","product","owner","acceptance"],"submit":["mid","actor","sha"],"attest":["mid","actor","sha","kind","reference"],"close":["mid","actor","sha"],"list":[],"gaps":["mid"],"history":["mid"]}.items():
        sp=s.add_parser(cmd)
        for a in args: sp.add_argument(a)
    a=p.parse_args();db=connect(a.db)
    try:
        d=vars(a);cmd=d.pop("cmd");d.pop("db")
        if cmd=="init": return
        if cmd in ("create","submit","attest","close"): globals()[cmd](db,**d)
        elif cmd=="list": print(json.dumps([dict(r) for r in db.execute("SELECT * FROM mission ORDER BY id")],indent=2))
        elif cmd=="gaps": print(json.dumps(gaps(db,a.mid)))
        elif cmd=="history": print(json.dumps([dict(r) for r in db.execute("SELECT * FROM event WHERE mission=? ORDER BY seq",(a.mid,))],indent=2))
    finally: db.close()
if __name__=="__main__": main()
