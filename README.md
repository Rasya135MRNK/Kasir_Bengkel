# Website Bengkel UTC

Sistem website servis elektronik & gadget **Bengkel UTC** (MVP) berdasarkan dokumen proposal: `Proposal_Pengembangan_Website_Bengkel_UTC.doc`.

Aplikasi ini memungkinkan pelanggan melihat layanan, mengajukan permintaan servis, mendapat nomor tiket, dan mengecek status servis. Admin dapat login untuk mengelola tiket dan memperbarui status pengerjaan.

## Stack
- **Backend:** FastAPI (Python)
- **Frontend:** HTML5 + Tailwind CSS (CDN) + Vanilla JavaScript
- **Database:** MariaDB / MySQL (dengan fallback SQLite otomatis untuk development)
- **Arsitektur:** 1 aplikasi FastAPI yang sekaligus men-serve frontend statis (same-origin, API di `/api/...`)

## Fitur MVP
### Publik
- Beranda, layanan, artikel/FAQ, kontak/lokasi (Universitas Darussalam Gontor, Gedung Zubair Lantai 2; WhatsApp +62 838-9967-4625; Senin–Kamis 07.00–15.00).
- Form pemesanan servis (**tanpa upload foto**).
- Nomor tiket otomatis setelah submit.
- Cek status servis berdasarkan nomor tiket (hanya menampilkan status/catatan publik, **tanpa data pribadi pelanggan**).

### Admin
- Login admin.
- Dashboard ringkasan tiket.
- Daftar tiket + filter (status/tanggal/pencarian) + pagination.
- Detail tiket + update status + catatan publik untuk pelanggan.
- Riwayat status tiket.

## Struktur Folder
```text
.
├── backend/
│   ├── app/
│   │   ├── core/        # config & security (JWT/cookie, hash password)
│   │   ├── db/          # engine/session/base (MySQL + fallback SQLite)
│   │   ├── models/      # SQLAlchemy models
│   │   ├── schemas/     # Pydantic schemas
│   │   ├── routers/     # public & admin API
│   │   ├── utils/       # generator nomor tiket
│   │   └── main.py      # FastAPI app + serve frontend statis + seed
│   ├── .env.example
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── index.html
│   ├── layanan.html
│   ├── pesan-servis.html
│   ├── cek-status.html
│   ├── artikel.html
│   ├── kontak.html
│   ├── admin/
│   │   ├── login.html
│   │   └── dashboard.html
│   ├── js/
│   │   └── api.js
│   └── assets/
├── .gitignore
├── Proposal_Pengembangan_Website_Bengkel_UTC.doc
└── README.md
```

## Pembagian Tugas (3 Orang)

> Pembagian ini bisa dipetakan ke anggota tim proposal (Dhiyau Kaukab, Rasya Naufal, Baso Akbar) sesuai kesepakatan.

### Orang 1 — Backend & Database (API)
**Fokus:** server, database, autentikasi, dan kontrak API.

**Tanggung jawab:**
- Setup backend FastAPI (`backend/app`, `run.py`, `requirements.txt`, `.env.example`).
- Konfigurasi DB MariaDB/MySQL + fallback SQLite development (`core/config.py`, `db/session.py`).
- Desain model/tabel: `admins`, `services`, `service_requests`, `ticket_status_logs`.
- Seed data awal (admin default + contoh layanan).
- Util nomor tiket unik (`UTC-YYYYMMDD-XXXX`).
- Endpoint publik:
  - `GET /api/health`
  - `GET /api/services`
  - `POST /api/tickets` (buat tiket + status awal `menunggu_konfirmasi`)
  - `GET /api/tickets/{ticket_code}` (status/update/catatan publik saja, **tanpa data pribadi**)
- Endpoint admin:
  - `POST /api/admin/login`, `POST /api/admin/logout`, `GET /api/admin/me`
  - `GET /api/admin/summary`
  - `GET /api/admin/tickets` (filter `status`/`q`/`date_from`/`date_to` + pagination)
  - `GET /api/admin/tickets/{id}`
  - `PATCH /api/admin/tickets/{id}/status`
- Keamanan dasar: hash password, auth token/cookie admin, validasi input Pydantic.

**File utama:**
- `backend/app/main.py`
- `backend/app/core/*`
- `backend/app/db/*`
- `backend/app/models/*`
- `backend/app/schemas/*`
- `backend/app/routers/*`
- `backend/app/utils/*`
- `backend/.env.example`, `backend/requirements.txt`, `backend/run.py`

### Orang 2 — Frontend Publik (Halaman Pelanggan)
**Fokus:** UI/UX pelanggan, responsif, dan integrasi API publik.

**Tanggung jawab:**
- Layout publik konsisten (header/nav/footer, mobile menu, Tailwind).
- Halaman publik:
  - `index.html` (beranda, CTA, keunggulan, ringkasan layanan/FAQ)
  - `layanan.html` (data dari `GET /api/services`)
  - `pesan-servis.html` (form ke `POST /api/tickets`, tampilkan nomor tiket)
  - `cek-status.html` (cek `GET /api/tickets/{ticket_code}`, timeline status)
  - `artikel.html` (FAQ/tips perawatan, konten statis MVP)
  - `kontak.html` (alamat/jam/WA/peta placeholder)
- Helper JS: `frontend/js/api.js` (fetch, format tanggal, label/badge status, escape HTML).
- Validasi form UI + state loading/error/kosong/sukses.
- Tampilan responsif mobile/desktop.

**File utama:**
- `frontend/index.html`
- `frontend/layanan.html`
- `frontend/pesan-servis.html`
- `frontend/cek-status.html`
- `frontend/artikel.html`
- `frontend/kontak.html`
- `frontend/js/api.js`
- `frontend/assets/*`

### Orang 3 — Frontend Admin + Integrasi & QA
**Fokus:** dashboard admin, alur end-to-end, pengujian, dan dokumentasi.

**Tanggung jawab:**
- Halaman admin:
  - `frontend/admin/login.html` (login, redirect jika sudah login)
  - `frontend/admin/dashboard.html` (ringkasan, tabel tiket, filter, detail modal, update status)
- Integrasi end-to-end admin (login → lihat tiket → update status → logout).
- Memastikan frontend publik + admin berjalan lewat FastAPI (same-origin).
- QA MVP:
  - form valid/invalid
  - nomor tiket unik
  - cek status valid/invalid (tidak bocor data pribadi)
  - akses admin terlindungi
  - update status tersimpan dan tampil di cek status publik
  - responsif dasar (desktop/mobile)
- Menulis/merapikan dokumentasi (`README.md`) dan koordinasi kontrak API.

**File utama:**
- `frontend/admin/login.html`
- `frontend/admin/dashboard.html`
- `README.md`
- (koordinasi perbaikan lintas file saat integrasi)

## Kontrak Bersama (Tim)
- **Base URL API:** `/api` (same-origin)
- **Status tiket:** `menunggu_konfirmasi`, `pemeriksaan`, `menunggu_persetujuan`, `dalam_perbaikan`, `selesai`, `diambil`, `dibatalkan` (opsional)
- **Contoh respons:**
  - `POST /api/tickets` → `{ "ticket_code": "UTC-20261230-AB12", "status": "...", "message": "..." }`
  - `GET /api/tickets/{code}` → `{ "ticket_code": "...", "status": "...", "updated_at": "...", "public_notes": [...] }`
- **Format error:** `{ "detail": "..." }`
- **Privasi:** endpoint cek status publik **tidak boleh** mengembalikan data pribadi pelanggan.

## Alur Kerja yang Disarankan
1. **Orang 1** menyiapkan skeleton backend + endpoint + seed data.
2. **Orang 2** membangun halaman publik (bisa mock dulu, lalu sambung API).
3. **Orang 3** membangun halaman admin + uji integrasi end-to-end.
4. Review bersama, perbaiki bug, lalu demo/rilis MVP.

## Prasyarat
- Python 3.10+ (disarankan 3.11+; proyek ini juga sudah diuji di Python 3.14)
- MariaDB / MySQL (opsional untuk development karena ada fallback SQLite)

## Cara Menjalankan

### 1) Setup backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### 2) Jalankan aplikasi
```bash
python run.py
```
Buka:
- Publik: `http://127.0.0.1:8000/`
- Admin: `http://127.0.0.1:8000/admin/login.html`

> **Mode development tanpa MariaDB:** jika MySQL/MariaDB belum jalan, aplikasi otomatis fallback ke SQLite (`backend/kasirbengkel.db`) agar tetap bisa dipakai. Cek database aktif lewat `GET /api/health` (`"mysql"` atau `"sqlite"`).

## Konfigurasi Database MariaDB/MySQL (opsional / produksi)
1. Buat database:
   ```sql
   CREATE DATABASE kasirbengkel CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
2. Buat user (contoh):
   ```sql
   CREATE USER IF NOT EXISTS 'kasir'@'localhost' IDENTIFIED BY 'kasir123';
   GRANT ALL PRIVILEGES ON kasirbengkel.* TO 'kasir'@'localhost';
   FLUSH PRIVILEGES;
   ```
3. Sesuaikan `backend/.env`:
   ```env
   DATABASE_URL=mysql+pymysql://kasir:kasir123@localhost:3306/kasirbengkel
   ```
4. Restart aplikasi.

## Akun Admin Default (Seed Otomatis)
Saat pertama jalan, sistem otomatis membuat tabel, akun admin default (jika belum ada), dan contoh layanan (jika kosong).

- **Username:** `admin`
- **Password:** `admin123`

> Segera ganti `SECRET_KEY` dan kredensial admin untuk penggunaan nyata.

## Endpoint API (Ringkas)
### Publik
- `GET /api/health`
- `GET /api/services`
- `POST /api/tickets`
- `GET /api/tickets/{ticket_code}`

### Admin
- `POST /api/admin/login`
- `POST /api/admin/logout`
- `GET /api/admin/me`
- `GET /api/admin/summary`
- `GET /api/admin/tickets`
- `GET /api/admin/tickets/{ticket_id}`
- `PATCH /api/admin/tickets/{ticket_id}/status`

## Catatan / Batasan MVP
- Belum ada upload foto keluhan (ditunda).
- Belum ada pembayaran online, notifikasi otomatis WA/SMS, manajemen stok, akuntansi.
- Pelacakan status berbasis update admin/teknisi (bukan real-time tracking lokasi).
- Estimasi pengerjaan dan kebijakan garansi disampaikan langsung oleh admin Bengkel UTC.
- Untuk produksi: set `DEBUG=false` (cookie otomatis `secure=True`, CORS tidak terbuka, `SECRET_KEY` wajib diganti), jalankan di HTTPS, dan matikan `ALLOW_SQLITE_FALLBACK`.

## Deploy ke Railway (FastAPI + MySQL)

Aplikasi sudah menyediakan `Dockerfile` di root yang men-serve `frontend/` dan `/api` dalam satu kontainer.

1. Inisialisasi git & push ke GitHub (pastikan `.env`, `*.db`, `.venv` tidak ikut ter-commit):
   ```bash
   git init
   git add .
   git commit -m "Initial deploy"
   git branch -M main
   git remote add origin <URL_REPO_GITHUB>
   git push -u origin main
   ```
2. Di Railway: **+ New → Database → MySQL** (volume persisten otomatis).
3. **+ New → GitHub Repo** → pilih repo ini → Railway mendeteksi `Dockerfile` → **Generate Domain** (HTTPS aktif otomatis).
4. Set **Variables** pada web service:
   ```env
   DATABASE_URL=mysql+pymysql://${{MySQL.MYSQLUSER}}:${{MySQL.MYSQLPASSWORD}}@${{MySQL.MYSQLHOST}}:${{MySQL.MYSQLPORT}}/${{MySQL.MYSQLDATABASE}}
   ALLOW_SQLITE_FALLBACK=false
   DEBUG=false
   SECRET_KEY=<hasil: python3 -c "import secrets; print(secrets.token_hex(32))">
   ADMIN_DEFAULT_USERNAME=admin
   ADMIN_DEFAULT_PASSWORD=<password admin yang kuat>
   APP_NAME=Bengkel UTC API
   ```
   Sesuaikan `MySQL` dengan nama service database Anda. `PORT` diisi otomatis oleh Railway.
5. Saat startup, aplikasi otomatis membuat tabel, akun admin default, dan 4 layanan awal di MySQL.
6. Verifikasi:
   - `GET https://<domain>/api/health` → `"database": "mysql"`.
   - Buat tiket di `/pesan-servis.html`, cek di `/cek-status.html`, lalu login `/admin/login.html` untuk mengubah status.
   - Aktifkan backup volume MySQL di Railway dan batasi TCP proxy bila tidak dibutuhkan.

## Troubleshooting
- **`ModuleNotFoundError: No module named 'fastapi'`** → venv belum aktif / dependency belum terinstall.
- **`ModuleNotFoundError: No module named 'app'`** → jalankan dari folder `backend/`.
- **`Can't connect to MySQL server`** → MariaDB/MySQL belum jalan atau `DATABASE_URL` salah. Untuk dev, biarkan `ALLOW_SQLITE_FALLBACK=true`.
- **Gagal `apt install mariadb-server` (conflict `perlapi-5.38.2`)** → sumber APT masih menunjuk `noble` padahal sistem Ubuntu 26.04 (`resolute`). Ubah `Suites` di `/etc/apt/sources.list.d/ubuntu.sources` ke `resolute*`, lalu `sudo apt update` dan install ulang.
- **Login admin gagal** → cek `ADMIN_DEFAULT_*` di `.env` (untuk seed awal) atau data di tabel `admins`.
- **Perubahan `.env` tidak terbaca** → restart server.
