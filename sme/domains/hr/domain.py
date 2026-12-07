from pydantic import BaseModel, Field

class HREntry(BaseModel):
    staff_hours: int = Field(ge=0)
    absence_hours: int = Field(ge=0)

def summarize(rows):
    return {key: sum(row[key] for row in rows) for key in ['staff_hours', 'absence_hours']}
