import secrets
import string
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.service_request import ServiceRequest

ALPHABET = string.ascii_uppercase + string.digits


def _candidate_code() -> str:
    date_part = datetime.now().strftime("%Y%m%d")
    suffix = "".join(secrets.choice(ALPHABET) for _ in range(4))
    return f"UTC-{date_part}-{suffix}"


def generate_ticket_code(db: Session, max_attempts: int = 20) -> str:
    for _ in range(max_attempts):
        code = _candidate_code()
        exists = db.query(ServiceRequest.id).filter(ServiceRequest.ticket_code == code).first()
        if not exists:
            return code
    raise RuntimeError("Gagal membuat nomor tiket unik")
