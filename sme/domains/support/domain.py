from pydantic import BaseModel, Field

class SupportEntry(BaseModel):
    opened: int = Field(ge=0)
    resolved: int = Field(ge=0)

def summarize(rows):
    return {key: sum(row[key] for row in rows) for key in ['opened', 'resolved']}
