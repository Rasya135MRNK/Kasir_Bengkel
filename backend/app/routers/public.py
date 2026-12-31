from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models.service import Service
from app.models.service_request import ServiceRequest
from app.models.ticket_status_log import TicketStatusLog
from app.schemas.service import HealthOut, ServiceOut
from app.schemas.ticket import PublicNoteOut, TicketCreate, TicketCreateResponse, TicketPublicStatusOut
from app.utils.ticket import generate_ticket_code

router = APIRouter(prefix="/api", tags=["public"])


@router.get("/health", response_model=HealthOut)
def health():
    return HealthOut(
        status="ok",
        app=settings.app_name,
        database=settings.active_database,
        time=datetime.now(timezone.utc),
    )


@router.get("/services", response_model=list[ServiceOut])
def list_services(db: Session = Depends(get_db)):
    return (
        db.query(Service)
        .filter(Service.is_active.is_(True))
        .order_by(Service.sort_order.asc(), Service.id.asc())
        .all()
    )


@router.post("/tickets", response_model=TicketCreateResponse, status_code=status.HTTP_201_CREATED)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db)):
    service = None
    if payload.service_id is not None:
        service = db.query(Service).filter(Service.id == payload.service_id, Service.is_active.is_(True)).first()
        if not service:
            raise HTTPException(status_code=400, detail="Layanan tidak ditemukan")

    ticket = ServiceRequest(
        ticket_code=generate_ticket_code(db),
        customer_name=payload.customer_name.strip(),
        customer_phone=payload.customer_phone.strip(),
        customer_email=(payload.customer_email.strip() if payload.customer_email else None),
        device_type=payload.device_type.strip(),
        brand_model=payload.brand_model.strip(),
        complaint=payload.complaint.strip(),
        service_id=service.id if service else None,
        status="menunggu_konfirmasi",
    )
    db.add(ticket)
    db.flush()

    log = TicketStatusLog(
        ticket_id=ticket.id,
        status="menunggu_konfirmasi",
        public_note="Tiket diterima. Menunggu konfirmasi admin.",
    )
    db.add(log)
    db.commit()

    return TicketCreateResponse(
        ticket_code=ticket.ticket_code,
        status=ticket.status,
        message="Permintaan servis berhasil dibuat. Simpan nomor tiket Anda.",
    )


@router.get("/tickets/{ticket_code}", response_model=TicketPublicStatusOut)
def get_ticket_status(ticket_code: str, db: Session = Depends(get_db)):
    code = ticket_code.strip().upper()
    ticket = db.query(ServiceRequest).filter(ServiceRequest.ticket_code == code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Nomor tiket tidak ditemukan")

    notes = (
        db.query(TicketStatusLog)
        .filter(TicketStatusLog.ticket_id == ticket.id)
        .order_by(TicketStatusLog.created_at.desc(), TicketStatusLog.id.desc())
        .all()
    )
    return TicketPublicStatusOut(
        ticket_code=ticket.ticket_code,
        status=ticket.status,
        updated_at=ticket.updated_at,
        public_notes=[PublicNoteOut.model_validate(n) for n in notes],
    )
