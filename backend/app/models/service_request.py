from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

TICKET_STATUSES = [
    "menunggu_konfirmasi",
    "pemeriksaan",
    "menunggu_persetujuan",
    "dalam_perbaikan",
    "selesai",
    "diambil",
    "dibatalkan",
]


class ServiceRequest(Base):
    __tablename__ = "service_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    ticket_code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    customer_name: Mapped[str] = mapped_column(String(120), nullable=False)
    customer_phone: Mapped[str] = mapped_column(String(30), nullable=False)
    customer_email: Mapped[str | None] = mapped_column(String(120), nullable=True)
    device_type: Mapped[str] = mapped_column(String(80), nullable=False)
    brand_model: Mapped[str] = mapped_column(String(120), nullable=False)
    complaint: Mapped[str] = mapped_column(Text, nullable=False)
    service_id: Mapped[int | None] = mapped_column(ForeignKey("services.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="menunggu_konfirmasi", index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    service = relationship("Service", back_populates="tickets")
    status_logs = relationship(
        "TicketStatusLog",
        back_populates="ticket",
        cascade="all, delete-orphan",
        order_by="TicketStatusLog.created_at.desc()",
    )
