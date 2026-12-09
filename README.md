# Restaurant Reservation API

FastAPI'da yozilgan restoran stollarini bron qilish tizimi: restoranlar, stollar va vaqt bo'yicha bronlar.

**Muallif:** Jamoliddin O'sarov

**Texnologiyalar:** FastAPI · PostgreSQL · SQLAlchemy · Alembic · Pydantic · JWT

## Imkoniyatlar

- **Autentifikatsiya:** ro'yxatdan o'tish va JWT orqali kirish, parollar bcrypt bilan xeshlanadi.
- **Rollar:** restoran va stol qo'shish faqat admin (superuser) uchun. Bron holatini egasi yoki admin o'zgartiradi.
- **Vaqt to'qnashuvi tekshiruvi:** bitta stolni bir vaqt oralig'ida ikki marta band qilib bo'lmaydi. Vaqtlar kesishsa, so'rov rad etiladi.
- **Bo'sh stollar:** tanlangan restoran va vaqt oralig'ida bo'sh turgan stollar ro'yxati.
- **Bron holatlari:** `pending`, `confirmed`, `cancelled`.

## API (`/api/v1`)

| Bo'lim | Endpointlar |
| --- | --- |
| Auth | `POST /auth/register`, `POST /auth/login` |
| Restaurants | `GET /restaurants/`, `POST /restaurants/` (admin), `GET /restaurants/{id}` |
| Tables | `GET /tables/restaurant/{restaurant_id}`, `POST /tables/` (admin) |
| Reservations | `GET /reservations/available`, `POST /reservations/`, `GET /reservations/my`, `PATCH /reservations/{id}/status` |

To'liq hujjat: `http://localhost:8000/docs` (Swagger UI).

## Ishga tushirish

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env        # DATABASE_URL va SECRET_KEY ni kiriting
alembic upgrade head
uvicorn app.main:app --reload
```

## Loyiha tuzilishi

```
app/
├── main.py              # FastAPI ilovasi
├── core/                # sozlamalar, baza ulanishi, JWT va parollar
├── models/              # User, Restaurant, Table, Reservation
├── schemas/             # Pydantic sxemalar
├── crud/                # baza bilan ishlash funksiyalari
└── api/v1/endpoints/    # auth, restaurants, tables, reservations
alembic/                 # migratsiyalar
```
