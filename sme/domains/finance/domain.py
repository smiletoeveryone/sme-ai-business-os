from pydantic import BaseModel, Field

class FinanceEntry(BaseModel):
    income: int = Field(ge=0)
    expense: int = Field(ge=0)

def summarize(rows):
    return {key: sum(row[key] for row in rows) for key in ['income', 'expense']}
