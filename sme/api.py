from datetime import date
from typing import Annotated
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
import httpx
from sme.config import Settings
from sme.db import make_sessions, Entry
from sme.security import authenticate,audit
from sme.domains.inventory.domain import Movement
from sme.domains.inventory.application import record
from sme.domains.finance.domain import FinanceEntry
from sme.domains.sales.domain import SalesEntry
from sme.domains.hr.domain import HREntry
from sme.domains.projects.domain import ProjectEntry
from sme.domains.support.domain import SupportEntry
from sme.domains.reporting.application import weekly,aggregate
from sme.agent import ask
from sme.line import valid_signature,issue_code,process

def create_app(settings=None, sessions=None):
    settings=settings or Settings()
    sessions=sessions or make_sessions(settings.database_url)
    app=FastAPI(title="SME AI Business OS",version="0.1.0")
    bearer=HTTPBearer()
    def db():
        with sessions() as session:
            yield session
    def auth(credentials: HTTPAuthorizationCredentials=Depends(bearer), session:Session=Depends(db)):
        try:
            return authenticate(session,credentials.credentials)
        except PermissionError:
            raise HTTPException(401,"invalid credential")
    def guard(p,scope,session):
        try:
            p.require(scope)
        except PermissionError:
            audit(session,p,scope,"denied")
            session.commit()
            raise HTTPException(403,"forbidden")
    @app.get("/health")
    def health(): return {"status":"ok"}
    @app.post("/v1/inventory/movements",status_code=201)
    def movement(day:date,body:Movement,p=Depends(auth),session=Depends(db)):
        guard(p,"inventory:write",session)
        try:
            result=record(session,p.tenant,day,body)
        except ValueError as e:
            session.rollback()
            audit(session,p,"inventory:write","rejected")
            session.commit()
            raise HTTPException(409,str(e))
        audit(session,p,"inventory:write","success")
        session.commit()
        return result
    def endpoint(domain,schema):
        def write(day:date,body,p=Depends(auth),session=Depends(db)):
            guard(p,f"{domain}:write",session)
            session.add(Entry(tenant=p.tenant,domain=domain,day=day,payload=body.model_dump()))
            audit(session,p,f"{domain}:write","success")
            session.commit()
            return {"recorded":True}
        write.__annotations__["body"]=schema
        return write
    for name,schema in [("finance",FinanceEntry),("sales",SalesEntry),("hr",HREntry),("projects",ProjectEntry),("support",SupportEntry)]:
        app.add_api_route(f"/v1/{name}/entries",endpoint(name,schema),methods=["POST"],status_code=201,name=f"record_{name}")
    @app.get("/v1/reports/weekly/{domain}")
    def report(domain:str,start:date,p=Depends(auth),session=Depends(db)):
        guard(p,f"{domain}:read",session)
        try:
            result=weekly(session,p,start,domain)
        except ValueError:
            raise HTTPException(404,"unknown domain")
        audit(session,p,f"{domain}:read","success")
        session.commit()
        return result
    @app.get("/v1/reports/weekly")
    def all_reports(start:date,p=Depends(auth),session=Depends(db)):
        guard(p,"reporting:read",session)
        result=aggregate(session,p,start)
        audit(session,p,"reporting:read","success")
        session.commit()
        return result
    class Question(BaseModel):
        question:str=Field(min_length=1,max_length=2000)
    @app.post("/v1/agent/ask")
    def agent(body:Question,p=Depends(auth),session=Depends(db)):
        try:
            return ask(session,p,body.question,settings)
        except PermissionError:
            raise HTTPException(403,"forbidden")
        except (ValueError,httpx.HTTPError,KeyError):
            raise HTTPException(503,"model unavailable or invalid tool call")
    @app.post("/v1/line/link-code")
    def link(p=Depends(auth),session=Depends(db)):
        return {"code":issue_code(session,p),"expires_in":300}
    @app.post("/webhooks/line")
    async def webhook(request:Request,session=Depends(db)):
        body=await request.body()
        if not valid_signature(body,request.headers.get("x-line-signature"),settings.line_channel_secret):
            raise HTTPException(401,"invalid signature")
        payload=await request.json()
        for event in payload.get("events",[]):
            process(session,event,settings)
        return {"ok":True}
    return app

app=create_app()
