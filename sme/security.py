from dataclasses import dataclass
from hashlib import sha256
from sqlalchemy import select
from sme.db import Account, Audit

def digest(value: str) -> str:
    return sha256(value.encode()).hexdigest()

@dataclass(frozen=True)
class Principal:
    id: str
    tenant: str
    scopes: frozenset[str]

    def require(self, scope):
        if scope not in self.scopes:
            raise PermissionError(scope)

def principal(account):
    return Principal(account.id, account.tenant, frozenset(account.scopes))

def authenticate(db, token):
    account = db.scalar(select(Account).where(Account.token_hash == digest(token)))
    if not account:
        raise PermissionError("invalid credential")
    return principal(account)

def audit(db, p, action, outcome):
    db.add(Audit(tenant=p.tenant, actor=p.id, action=action, outcome=outcome))
