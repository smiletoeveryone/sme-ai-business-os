from pydantic import BaseModel, Field

class ProjectEntry(BaseModel):
    completed: int = Field(ge=0)
    overdue: int = Field(ge=0)

def summarize(rows):
    return {key: sum(row[key] for row in rows) for key in ['completed', 'overdue']}
