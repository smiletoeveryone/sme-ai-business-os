import base64, hmac, hashlib, secrets, time, json
import httpx
from sqlalchemy import select, delete
from sme.db import Account, LinkCode, Event
from sme.security import digest, principal, audit
from sme.agent import ask
from sqlalchemy.exc import IntegrityError

def valid_signature(body, signature, secret):
    if not secret or not signature:
        return False
    expected=base64.b64encode(hmac.digest(secret.encode(),body,"sha256")).decode()
    return hmac.compare_digest(expected,signature)

def issue_code(db,p):
    code=secrets.token_urlsafe(24)
    db.add(LinkCode(digest=digest(code),account_id=p.id,expires=int(time.time())+300))
    db.commit()
    return code

def bind(db,code,line_id):
    item=db.scalar(select(LinkCode).where(LinkCode.digest==digest(code)).with_for_update())
    if not item or item.expires < time.time():
        return False
    account=db.scalar(select(Account).where(Account.id==item.account_id).with_for_update())
    if not account or account.line_id is not None:
        return False
    if db.scalar(select(Account.id).where(Account.line_id==line_id)):
        return False
    account.line_id=line_id
    db.delete(item)
    audit(db,principal(account),"line:link","success")
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return False
    return True

def process(db,event,settings):
    event_id=event.get("webhookEventId")
    source=event.get("source",{})
    if not event_id or source.get("type")!="user" or event.get("type")!="message" or event.get("message",{}).get("type")!="text":
        return
    line_id=source.get("userId")
    if not line_id:
        return
    db.add(Event(id=event_id))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return
    text=event["message"]["text"]
    if text.startswith("綁定 "):
        message="綁定成功" if bind(db,text[3:].strip(),line_id) else "綁定失敗"
    else:
        account=db.scalar(select(Account).where(Account.line_id==line_id))
        if not account:
            message="請先於企業系統取得一次性綁定碼"
        else:
            try:
                message=json.dumps(ask(db,principal(account),text[:2000],settings),ensure_ascii=False)
            except (ValueError,PermissionError,httpx.HTTPError,KeyError):
                message="無法完成查詢，請確認權限或稍後重試"
    if settings.line_channel_access_token and event.get("replyToken"):
        response=httpx.post("https://api.line.me/v2/bot/message/reply",headers={"Authorization":f"Bearer {settings.line_channel_access_token}"},json={"replyToken":event["replyToken"],"messages":[{"type":"text","text":message[:4500]}]},timeout=10)
        response.raise_for_status()
