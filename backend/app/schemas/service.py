from datetime import datetime

from pydantic import BaseModel


class ServiceOut(BaseModel):
    id: int
    name: str
    description: str | None = None
    category: str | None = None

    model_config = {"from_attributes": True}


class HealthOut(BaseModel):
    status: str
    app: str
    database: str
    time: datetime
