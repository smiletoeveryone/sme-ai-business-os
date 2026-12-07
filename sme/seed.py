"""Explicit demo account provisioning; prints a fresh bearer credential once."""
import secrets
from datetime import date
from sme.db import make_sessions,Account,Entry
from sme.security import digest
from sme.domains.inventory.application import record
from sme.domains.inventory.domain import Movement
from sme.domains.reporting.application import DOMAINS

def main():
    with make_sessions()() as db:
        if db.get(Account,"demo"):
            raise SystemExit("Demo already exists; no credentials changed.")
        token=secrets.token_urlsafe(32)
        db.add(Account(id="demo",tenant="demo-company",token_hash=digest(token),scopes=["reporting:read"]+[f"{d}:{s}" for d in DOMAINS for s in ("read","write")]))
        day=date.today()
        record(db,"demo-company",day,Movement(sku="DEMO-1",kind="purchase",quantity=100))
        record(db,"demo-company",day,Movement(sku="DEMO-1",kind="sale",quantity=12))
        for domain,payload in {"finance":{"income":120000,"expense":50000},"sales":{"leads":20,"won":4,"revenue":120000},"hr":{"staff_hours":160,"absence_hours":8},"projects":{"completed":3,"overdue":1},"support":{"opened":15,"resolved":12}}.items():
            db.add(Entry(tenant="demo-company",domain=domain,day=day,payload=payload))
        db.commit()
        print("Demo bearer token (keep private):",token)
if __name__=="__main__": main()
