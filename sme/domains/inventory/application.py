from sqlalchemy import select
from sme.db import Stock, Entry
from sme.domains.inventory.domain import Movement
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

def record(db, tenant, day, movement: Movement):
    insert = pg_insert if db.bind.dialect.name == "postgresql" else sqlite_insert
    db.execute(insert(Stock).values(tenant=tenant, sku=movement.sku, quantity=0).on_conflict_do_nothing())
    stock = db.scalar(select(Stock).where(Stock.tenant==tenant,Stock.sku==movement.sku).with_for_update())
    stock.quantity = movement.apply(stock.quantity)
    db.add(Entry(tenant=tenant, domain="inventory", day=day, payload=movement.model_dump()))
    return {"sku":stock.sku,"quantity":stock.quantity}
