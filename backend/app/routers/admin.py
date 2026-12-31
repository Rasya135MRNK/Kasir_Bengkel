from datetime import datetime, time, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    ADMIN_COOKIE_NAME,
    create_access_token,
    get_current_admin,
    verify_password,
)
from app.db.session import get_db
from app.models.admin import Admin
from app.models.service import Service
from app.models.service_request import ServiceRequest, TICKET_STATUSES
from app.models.ticket_status_log import TicketStatusLog
from app.schemas.admin import AdminLoginRequest, AdminLoginResponse, AdminOut, AdminSummaryOut
from app.schemas.ticket import (
    PublicNoteOut,
    TicketAdminDetail,
    TicketAdminListItem,
    TicketListResponse,
    TicketStatusUpdate,
)

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/login", response_model=AdminLoginResponse)
def login(payload: AdminLoginRequest, response: Response, db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.username == payload.username.strip()).first()
    if not admin or not verify_password(payload.password, admin.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Username atau password salah")

    token = create_access_token({"sub": str(admin.id), "username": admin.username})
    response.set_cookie(
        key=ADMIN_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=not settings.debug,
        max_age=settings.access_token_expire_minutes * 60,
        path="/",
    )
    return AdminLoginResponse(message="Login berhasil", admin=AdminOut.model_validate(admin))


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key=ADMIN_COOKIE_NAME, path="/")
    return {"message": "Logout berhasil"}


@router.get("/me", response_model=AdminOut)
def me(admin: Admin = Depends(get_current_admin)):
    return AdminOut.model_validate(admin)


@router.get("/summary", response_model=AdminSummaryOut)
def summary(db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    rows = db.query(ServiceRequest.status, func.count(ServiceRequest.id)).group_by(ServiceRequest.status).all()
    counts = {status_name: count for status_name, count in rows}
    data = {s: int(counts.get(s, 0)) for s in TICKET_STATUSES}
    data["total"] = int(sum(data.values()))
    return AdminSummaryOut(**data)


@router.get("/tickets", response_model=TicketListResponse)
def list_tickets(
    status_filter: str | None = Query(default=None, alias="status"),
    q: str | None = Query(default=None),
    date_from: str | None = Query(default=None),
    date_to: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    query = db.query(ServiceRequest)

    if status_filter:
        if status_filter not in TICKET_STATUSES:
            raise HTTPException(status_code=400, detail="Status filter tidak valid")
        query = query.filter(ServiceRequest.status == status_filter)

    if q:
        term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                ServiceRequest.ticket_code.ilike(term),
                ServiceRequest.customer_name.ilike(term),
                ServiceRequest.customer_phone.ilike(term),
                ServiceRequest.device_type.ilike(term),
                ServiceRequest.brand_model.ilike(term),
            )
        )

    def parse_date(value: str | None, end_of_day: bool = False) -> datetime | None:
        if not value:
            return None
        try:
            d = datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            raise HTTPException(status_code=400, detail="Format tanggal harus YYYY-MM-DD")
        return datetime.combine(d, time.max if end_of_day else time.min)

    dt_from = parse_date(date_from, end_of_day=False)
    dt_to = parse_date(date_to, end_of_day=True)
    if dt_from:
        query = query.filter(ServiceRequest.created_at >= dt_from)
    if dt_to:
        query = query.filter(ServiceRequest.created_at <= dt_to)

    total = query.count()
    items = (
        query.order_by(ServiceRequest.created_at.desc(), ServiceRequest.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return TicketListResponse(
        items=[TicketAdminListItem.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def _build_ticket_detail(ticket: ServiceRequest, db: Session) -> TicketAdminDetail:
    logs = (
        db.query(TicketStatusLog)
        .filter(TicketStatusLog.ticket_id == ticket.id)
        .order_by(TicketStatusLog.created_at.desc(), TicketStatusLog.id.desc())
        .all()
    )
    service_name = None
    if ticket.service_id:
        service = db.query(Service).filter(Service.id == ticket.service_id).first()
        service_name = service.name if service else None

    return TicketAdminDetail(
        id=ticket.id,
        ticket_code=ticket.ticket_code,
        customer_name=ticket.customer_name,
        customer_phone=ticket.customer_phone,
        customer_email=ticket.customer_email,
        device_type=ticket.device_type,
        brand_model=ticket.brand_model,
        complaint=ticket.complaint,
        service_id=ticket.service_id,
        service_name=service_name,
        status=ticket.status,
        created_at=ticket.created_at,
        updated_at=ticket.updated_at,
        status_logs=[PublicNoteOut.model_validate(log) for log in logs],
    )


@router.get("/tickets/{ticket_id}", response_model=TicketAdminDetail)
def get_ticket_detail(ticket_id: int, db: Session = Depends(get_db), _: Admin = Depends(get_current_admin)):
    ticket = db.query(ServiceRequest).filter(ServiceRequest.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Tiket tidak ditemukan")
    return _build_ticket_detail(ticket, db)


@router.patch("/tickets/{ticket_id}/status", response_model=TicketAdminDetail)
def update_ticket_status(
    ticket_id: int,
    payload: TicketStatusUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin),
):
    ticket = db.query(ServiceRequest).filter(ServiceRequest.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Tiket tidak ditemukan")

    ticket.status = payload.status
    ticket.updated_at = datetime.now(timezone.utc)
    log = TicketStatusLog(
        ticket_id=ticket.id,
        status=payload.status,
        public_note=(payload.public_note.strip() if payload.public_note else None),
        created_by_admin_id=admin.id,
    )
    db.add(log)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    return _build_ticket_detail(ticket, db)
