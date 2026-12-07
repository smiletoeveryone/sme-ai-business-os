from pydantic import BaseModel, Field
from typing import Literal

class Movement(BaseModel):
    sku: str = Field(min_length=1,max_length=100)
    kind: Literal["purchase","sale","adjust_in","adjust_out"]
    quantity: int = Field(gt=0,le=1_000_000)

    def apply(self, current: int) -> int:
        result = current + self.quantity if self.kind in ("purchase","adjust_in") else current - self.quantity
        if result < 0:
            raise ValueError("insufficient stock")
        return result

def summarize(rows):
    return {kind: sum(r["quantity"] for r in rows if r["kind"] == kind) for kind in ("purchase","sale","adjust_in","adjust_out")}
