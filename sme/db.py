from datetime import date, datetime, timezone
from sqlalchemy import String, Integer, Date, DateTime, JSON, UniqueConstraint, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from sme.config import Settings

class Base(DeclarativeBase): pass

class Entry(Base):
    __tablename__ = "entries"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant: Mapped[str] = mapped_column(String(100), index=True)
    domain: Mapped[str] = mapped_column(String(30))
    day: Mapped[date] = mapped_column(Date)
    payload: Mapped[dict] = mapped_column(JSON)

class Stock(Base):
    __tablename__ = "stock"
    tenant: Mapped[str] = mapped_column(String(100), primary_key=True)
    sku: Mapped[str] = mapped_column(String(100), primary_key=True)
    quantity: Mapped[int] = mapped_column(Integer, default=0)

class Account(Base):
    __tablename__ = "accounts"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    tenant: Mapped[str] = mapped_column(String(100))
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    scopes: Mapped[list] = mapped_column(JSON)
    line_id: Mapped[str | None] = mapped_column(String(100), unique=True, nullable=True)

class LinkCode(Base):
    __tablename__ = "link_codes"
    digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    account_id: Mapped[str] = mapped_column(String(100))
    expires: Mapped[int] = mapped_column(Integer)

class Event(Base):
    __tablename__ = "line_events"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)

class Audit(Base):
    __tablename__ = "audit"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant: Mapped[str] = mapped_column(String(100), index=True)
    actor: Mapped[str] = mapped_column(String(100))
    action: Mapped[str] = mapped_column(String(100))
    outcome: Mapped[str] = mapped_column(String(30))
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

def make_sessions(url=None):
    engine = create_engine(url or Settings().database_url, pool_pre_ping=True)
    return sessionmaker(engine, expire_on_commit=False)
