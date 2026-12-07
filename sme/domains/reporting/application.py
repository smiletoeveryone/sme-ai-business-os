from datetime import date, timedelta
from sqlalchemy import select
from sme.db import Entry
from sme.domains.inventory import domain as inventory
from sme.domains.finance import domain as finance
from sme.domains.sales import domain as sales
from sme.domains.hr import domain as hr
from sme.domains.projects import domain as projects
from sme.domains.support import domain as support

DOMAINS = {m.__name__.split(".")[-2]: m for m in (inventory, finance, sales, hr, projects, support)}

def weekly(db, p, start: date, domain: str):
    p.require(f"{domain}:read")
    if domain not in DOMAINS:
        raise ValueError("unknown domain")
    rows = db.scalars(select(Entry.payload).where(Entry.tenant==p.tenant, Entry.domain==domain, Entry.day>=start, Entry.day<start+timedelta(days=7))).all()
    return {"domain":domain,"start":str(start),"end_exclusive":str(start+timedelta(days=7)), "metrics":DOMAINS[domain].summarize(rows)}

def aggregate(db,p,start):
    p.require("reporting:read")
    return {"reports":[weekly(db,p,start,d) for d in DOMAINS if f"{d}:read" in p.scopes]}
