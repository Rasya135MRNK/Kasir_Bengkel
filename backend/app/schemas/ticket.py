from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.models.service_request import TICKET_STATUSES


class TicketCreate(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=120)
    customer_phone: str = Field(..., min_length=8, max_length=30)
    customer_email: str | None = Field(default=None, max_length=120)
    device_type: str = Field(..., min_length=2, max_length=80)
    brand_model: str = Field(..., min_length=2, max_length=120)
    complaint: str = Field(..., min_length=5, max_length=2000)
    service_id: int | None = None

    @field_validator("customer_email")
    @classmethod
    def normalize_email(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        return v or None

    @field_validator("customer_phone")
    @classmethod
    def normalize_phone(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 8:
            raise ValueError("Nomor HP tidak valid")
        return v


class TicketCreateResponse(BaseModel):
    ticket_code: str
    status: str
    message: str


class PublicNoteOut(BaseModel):
    status: str
    public_note: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TicketPublicStatusOut(BaseModel):
    ticket_code: str
    status: str
    updated_at: datetime
    public_notes: list[PublicNoteOut]


class TicketStatusUpdate(BaseModel):
    status: str
    public_note: str | None = Field(default=None, max_length=2000)

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in TICKET_STATUSES:
            raise ValueError("Status tidak valid")
        return v


class TicketAdminListItem(BaseModel):
    id: int
    ticket_code: str
    customer_name: str
    customer_phone: str
    device_type: str
    brand_model: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TicketAdminDetail(BaseModel):
    id: int
    ticket_code: str
    customer_name: str
    customer_phone: str
    customer_email: str | None = None
    device_type: str
    brand_model: str
    complaint: str
    service_id: int | None = None
    service_name: str | None = None
    status: str
    created_at: datetime
    updated_at: datetime
    status_logs: list[PublicNoteOut] = []

    model_config = {"from_attributes": True}


class TicketListResponse(BaseModel):
    items: list[TicketAdminListItem]
    total: int
    page: int
    page_size: int
