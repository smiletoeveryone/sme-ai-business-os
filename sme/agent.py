from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict
import httpx
from sme.domains.reporting.application import aggregate, weekly
from sme.security import audit

class ReportArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    start: date
    domain: Literal["inventory","finance","sales","hr","projects","support"] 
class AggregateArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    start: date

REGISTRY = {"weekly_report": (ReportArgs, lambda db,p,a: weekly(db,p,a.start,a.domain)), "aggregate_report": (AggregateArgs,lambda db,p,a: aggregate(db,p,a.start))}

class ToolCall(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Literal["weekly_report","aggregate_report"]
    arguments: dict

def execute(db,p,call):
    schema, handler = REGISTRY[call.name]
    try:
        result = handler(db,p,schema.model_validate(call.arguments))
    except (PermissionError, ValueError):
        audit(db,p,call.name,"denied")
        db.commit()
        raise
    audit(db,p,call.name,"success")
    db.commit()
    return result

def ask(db,p,question,settings):
    if settings.llm_provider == "disabled":
        raise ValueError("LLM disabled; use typed reporting APIs")
    prompt = (
        "Choose exactly one reporting tool. Return only a JSON object with name and arguments. "
        f"Today: {date.today()}. Weekly reports start on the requested date. "
        + str({name: schema.model_json_schema() for name,(schema,_) in REGISTRY.items()})
    )
    messages = [{"role":"system","content":prompt},{"role":"user","content":question}]
    url = settings.llm_url.rstrip("/")
    if settings.llm_provider == "ollama":
        response = httpx.post(url+"/api/chat",json={"model":settings.llm_model,"messages":messages,"stream":False,"format":"json"},timeout=30)
        response.raise_for_status()
        raw = response.json()["message"]["content"]
    elif settings.llm_provider == "vllm":
        response = httpx.post(url+"/v1/chat/completions",json={"model":settings.llm_model,"messages":messages,"temperature":0},timeout=30)
        response.raise_for_status()
        raw = response.json()["choices"][0]["message"]["content"]
    else:
        raise ValueError("unsupported provider")
    return execute(db,p,ToolCall.model_validate_json(raw))
