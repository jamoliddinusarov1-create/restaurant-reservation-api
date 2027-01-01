# Restaurant Reservation API

Restoran stollarini onlayn bron qilish uchun REST API. Asosiy vazifasi: bitta stol bir vaqtga ikki marta band qilinishining oldini olish.

## Imkoniyatlar

- Ro'yxatdan o'tish va JWT orqali kirish
- Restoran va stollarni qo'shish (faqat admin)
- Tanlangan vaqtda bo'sh stollarni qidirish
- Stol bron qilish: vaqt to'qnashuvi va o'tib ketgan sana tekshiriladi
- O'z bronlarini ko'rish va holatini o'zgartirish

## Texnologiyalar

Python, FastAPI, SQLAlchemy, PostgreSQL, Alembic, Pydantic, JWT

## Ishga tushirish

PostgreSQL ishlab turishi va `restaurant_db` nomli bo'sh baza yaratilgan bo'lishi kerak.

```bash
git clone https://github.com/jamoliddinusarov1-create/restaurant-reservation-api.git
cd restaurant-reservation-api

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # qiymatlarni o'zingizniki bilan almashtiring
alembic upgrade head
uvicorn app.main:app --reload
```

Swagger hujjati: http://127.0.0.1:8000/docs

Restoran va stollarni faqat admin qo'sha oladi. Ro'yxatdan o'tgach, foydalanuvchini bazada admin qiling:

```sql
UPDATE users SET is_superuser = true WHERE email = 'sizning@email.com';
```

## Testlar

Testlar xotiradagi SQLite bazasida ishlaydi, PostgreSQL kerak emas.

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Bir vaqtda kelgan so'rovlar testi PostgreSQL talab qiladi va `TEST_POSTGRES_URL` berilmasa o'tkazib yuboriladi. Unga alohida bo'sh baza bering: test undagi jadvallarni o'chiradi.

`main`ga har bir push va pull requestda testlar GitHub Actions'da ham ishga tushadi.

## Endpointlar

Barcha manzillar `/api/v1` bilan boshlanadi.

| Metod | Manzil | Vazifasi | Kim uchun |
|---|---|---|---|
| POST | `/auth/register` | Ro'yxatdan o'tish | Hamma |
| POST | `/auth/login` | JWT token olish | Hamma |
| GET | `/restaurants/` | Restoranlar ro'yxati | Hamma |
| GET | `/restaurants/{restaurant_id}` | Bitta restoran | Hamma |
| POST | `/restaurants/` | Restoran qo'shish | Admin |
| PATCH | `/restaurants/{restaurant_id}` | Restoranni tahrirlash | Admin |
| GET | `/tables/restaurant/{restaurant_id}` | Restoran stollari | Hamma |
| POST | `/tables/` | Stol qo'shish | Admin |
| GET | `/reservations/available` | Bo'sh stollar (`guests` bo'yicha sig'imi yetadiganlari) | Hamma |
| POST | `/reservations/` | Stol bron qilish | Foydalanuvchi |
| GET | `/reservations/my` | Mening bronlarim | Foydalanuvchi |
| GET | `/reservations/restaurant/{restaurant_id}` | Restoran bronlari (`day` bo'yicha) | Admin |
| PATCH | `/reservations/{reservation_id}/status` | Bron holatini o'zgartirish | Bron egasi yoki admin |

## Vaqt mintaqasi

Bronlar Toshkent vaqtida saqlanadi. `18:00+05:00` va `13:00+00:00` bitta vaqt deb hisoblanadi, mintaqasiz yuborilgan vaqt esa Toshkent vaqti deb olinadi. Boshqa mintaqa kerak bo'lsa, `.env` faylida `TIMEZONE` ni o'zgartiring.

## Loyiha tuzilishi

```
app/
├── api/v1/endpoints/   # endpointlar
├── core/               # sozlamalar, baza, xavfsizlik
├── crud/               # baza bilan ishlash
├── models/             # SQLAlchemy modellari
└── schemas/            # Pydantic sxemalari
alembic/                # migratsiyalar
tests/                  # testlar
```
