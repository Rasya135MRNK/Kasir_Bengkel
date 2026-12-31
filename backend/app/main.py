from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.admin import Admin
from app.models.service import Service
from app.routers import admin, public


def seed_data() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Seed default admin
        admin_exists = db.query(Admin).filter(Admin.username == settings.admin_default_username).first()
        if not admin_exists:
            db.add(
                Admin(
                    username=settings.admin_default_username,
                    password_hash=hash_password(settings.admin_default_password),
                    name=settings.admin_default_name,
                )
            )
            db.commit()

        # Seed default services
        has_services = db.query(Service).first()
        if not has_services:
            defaults = [
                Service(
                    name="Servis HP / Smartphone",
                    description="Perbaikan layar, baterai, port charger, software, dan masalah umum lainnya.",
                    category="Handphone",
                    is_active=True,
                    sort_order=1,
                ),
                Service(
                    name="Servis Laptop / PC",
                    description="Perbaikan hardware, install ulang, upgrade, dan pembersihan perangkat komputer.",
                    category="Komputer",
                    is_active=True,
                    sort_order=2,
                ),
                Service(
                    name="Servis Elektronik Rumah",
                    description="Pemeriksaan dan perbaikan perangkat elektronik umum sesuai kebutuhan.",
                    category="Elektronik",
                    is_active=True,
                    sort_order=3,
                ),
                Service(
                    name="Konsultasi & Pengecekan",
                    description="Cek kerusakan awal dan estimasi pengerjaan sebelum servis dilanjutkan.",
                    category="Konsultasi",
                    is_active=True,
                    sort_order=4,
                ),
            ]
            db.add_all(defaults)
            db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_data()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

# Same-origin architecture: CORS only for local dev or explicitly configured origins.
cors_origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
if cors_origins or settings.debug:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins if cors_origins else ["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(public.router)
app.include_router(admin.router)


@app.get("/api")
def api_root():
    return {"message": "Bengkel UTC API aktif", "docs": "/docs"}


frontend_dir = Path(settings.frontend_dir)
if frontend_dir.exists() and frontend_dir.is_dir():
    # Mount last so /api routes take precedence.
    app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")
else:

    @app.get("/")
    def root_fallback():
        return {
            "message": "Frontend belum ditemukan. API tetap aktif.",
            "frontend_dir": str(frontend_dir),
            "health": "/api/health",
        }
