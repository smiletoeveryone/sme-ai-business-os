import base64,hmac,json
from datetime import date
import pytest
from hypothesis import given,strategies as st
from fastapi.testclient import TestClient
from sme.api import create_app
from sme.config import Settings
from sme.db import Base,Account,make_sessions,Audit
from sme.security import digest,Principal
from sme.agent import ToolCall,execute
from sme.domains.inventory.domain import Movement
from sme.line import issue_code,bind
from sqlalchemy import select

@pytest.fixture
def system(tmp_path):
    sessions=make_sessions(f"sqlite:///{tmp_path}/test.db")
    Base.metadata.create_all(sessions.kw["bind"])
    with sessions() as db:
        for name,tenant,scopes in [("alice","a",["inventory:read","inventory:write","reporting:read","finance:read","finance:write"]),("bob","b",["inventory:read","reporting:read"])]:
            db.add(Account(id=name,tenant=tenant,token_hash=digest(name),scopes=scopes))
        db.commit()
    return TestClient(create_app(Settings(line_channel_secret="test-secret"),sessions)),sessions

def headers(name="alice"): return {"Authorization":f"Bearer {name}"}
DAY="2026-12-07"

@given(st.integers(0,1000000),st.integers(1,1000000))
def test_inventory_invariant(stock,qty):
    assert Movement(sku="x",kind="purchase",quantity=qty).apply(stock)==stock+qty
    if qty<=stock:
        assert Movement(sku="x",kind="sale",quantity=qty).apply(stock)==stock-qty
    else:
        with pytest.raises(ValueError): Movement(sku="x",kind="sale",quantity=qty).apply(stock)

def test_transaction_and_tenant(system):
    client,_=system
    url=f"/v1/inventory/movements?day={DAY}"
    assert client.post(url,headers=headers(),json={"sku":"X","kind":"purchase","quantity":5}).status_code==201
    assert client.post(url,headers=headers(),json={"sku":"X","kind":"sale","quantity":6}).status_code==409
    assert client.post(url,headers=headers(),json={"sku":"X","kind":"sale","quantity":5}).json()["quantity"]==0
    report=f"/v1/reports/weekly/inventory?start={DAY}"
    assert client.get(report,headers=headers()).json()["metrics"]["sale"]==5
    assert client.get(report,headers=headers("bob")).json()["metrics"]["sale"]==0
    assert client.post(url,headers=headers("bob"),json={"sku":"X","kind":"purchase","quantity":5}).status_code==403

def test_reporting(system):
    client,_=system
    assert client.post(f"/v1/finance/entries?day={DAY}",headers=headers(),json={"income":300,"expense":100}).status_code==201
    assert client.get(f"/v1/reports/weekly/finance?start={DAY}",headers=headers()).json()["metrics"]=={"income":300,"expense":100}
    result=client.get(f"/v1/reports/weekly?start={DAY}",headers=headers("bob")).json()
    assert [r["domain"] for r in result["reports"]]==["inventory"]
    assert client.get(f"/v1/reports/weekly/finance?start={DAY}",headers=headers("bob")).status_code==403

def test_tool_security(system):
    _,sessions=system
    p=Principal("bob","b",frozenset(["inventory:read"]))
    with sessions() as db:
        with pytest.raises(PermissionError): execute(db,p,ToolCall(name="weekly_report",arguments={"domain":"finance","start":DAY}))
        with pytest.raises(ValueError): execute(db,p,ToolCall(name="weekly_report",arguments={"domain":"inventory","start":DAY,"tenant":"a"}))
        assert len(db.scalars(select(Audit).where(Audit.outcome=="denied")).all())==2
    with pytest.raises(ValueError): ToolCall(name="delete_all",arguments={})

def test_signature_and_link(system):
    client,sessions=system
    body=json.dumps({"events":[]}).encode()
    assert client.post("/webhooks/line",content=body).status_code==401
    signature=base64.b64encode(hmac.digest(b"test-secret",body,"sha256")).decode()
    assert client.post("/webhooks/line",content=body,headers={"x-line-signature":signature}).status_code==200
    code=client.post("/v1/line/link-code",headers=headers()).json()["code"]
    with sessions() as db:
        assert bind(db,code,"line-user")
        assert not bind(db,code,"another-user")
        assert db.get(Account,"alice").line_id=="line-user"

def test_openapi(system):
    client,_=system
    assert client.get("/openapi.json").status_code==200
    assert client.get("/health").json()=={"status":"ok"}

def test_configured_database():
    import os
    from sme.config import Settings
    if not os.getenv("DATABASE_URL"): pytest.skip("PostgreSQL integration requires DATABASE_URL and migration")
    sessions=make_sessions(Settings().database_url)
    with sessions() as db:
        db.execute(select(Account).limit(1))
