from pydantic import BaseModel, Field

class SalesEntry(BaseModel):
    leads: int = Field(ge=0)
    won: int = Field(ge=0)
    revenue: int = Field(ge=0)

def summarize(rows):
    return {key: sum(row[key] for row in rows) for key in ['leads', 'won', 'revenue']}
