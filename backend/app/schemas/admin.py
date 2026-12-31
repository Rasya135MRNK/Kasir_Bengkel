from pydantic import BaseModel, Field


class AdminLoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1, max_length=128)


class AdminOut(BaseModel):
    id: int
    username: str
    name: str

    model_config = {"from_attributes": True}


class AdminLoginResponse(BaseModel):
    message: str
    admin: AdminOut


class AdminSummaryOut(BaseModel):
    total: int
    menunggu_konfirmasi: int = 0
    pemeriksaan: int = 0
    menunggu_persetujuan: int = 0
    dalam_perbaikan: int = 0
    selesai: int = 0
    diambil: int = 0
    dibatalkan: int = 0
