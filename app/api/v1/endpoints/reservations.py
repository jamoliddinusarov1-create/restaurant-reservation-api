from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_superuser, get_current_user
from app.core.database import get_db
from app.core.timezone import LocalDatetime, local_now
from app.crud.crud_reservation import (
    check_table_conflict,
    create_reservation,
    get_available_tables,
    get_reservation,
    get_restaurant_reservations,
    get_user_reservations,
    update_reservation_status,
)
from app.crud.crud_table import lock_table
from app.crud.crud_restaurant import get_restaurant
from app.models.user import User
from app.models.reservation import ReservationStatus
from app.schemas.reservation import (
    ReservationCreate,
    ReservationOut,
    ReservationUpdateStatus,
)
from app.schemas.table import TableOut

router = APIRouter()


@router.get("/available", response_model=List[TableOut])
def get_available_tables_endpoint(
    restaurant_id: int,
    start_time: LocalDatetime = Query(..., description="Format: YYYY-MM-DDTHH:MM:SS"),
    end_time: LocalDatetime = Query(..., description="Format: YYYY-MM-DDTHH:MM:SS"),
    guests: int = Query(1, ge=1, description="Mehmonlar soni"),
    db: Session = Depends(get_db),
):
    if start_time >= end_time:
        raise HTTPException(status_code=400, detail="Boshlanish vaqti tugash vaqtidan oldin bo'lishi kerak.")

    if not get_restaurant(db, restaurant_id=restaurant_id):
        raise HTTPException(status_code=404, detail="Restoran topilmadi.")

    return get_available_tables(
        db,
        restaurant_id=restaurant_id,
        start_time=start_time,
        end_time=end_time,
        guests=guests,
    )


@router.post("/", response_model=ReservationOut, status_code=status.HTTP_201_CREATED)
def create_new_reservation(
    reservation_in: ReservationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if reservation_in.start_time >= reservation_in.end_time:
        raise HTTPException(status_code=400, detail="Vaqt oralig'i noto'g'ri kiritilgan.")

    if reservation_in.start_time < local_now():
        raise HTTPException(status_code=400, detail="O'tib ketgan vaqtga bron qilib bo'lmaydi.")
    
    table = lock_table(db, table_id=reservation_in.table_id)
    if not table:
        raise HTTPException(status_code=404, detail="Stol topilmadi.")

    # Muhim qoida: Bir stol bir xil vaqtga ikki marta band qilinmasligi kerak
    has_conflict = check_table_conflict(
        db, 
        table_id=reservation_in.table_id, 
        start_time=reservation_in.start_time, 
        end_time=reservation_in.end_time
    )
    if has_conflict:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bu stol tanlangan vaqt oralig'ida allaqachon band qilingan!"
        )

    return create_reservation(db=db, reservation_in=reservation_in, user_id=current_user.id)


@router.get("/my", response_model=List[ReservationOut])
def get_my_reservations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_reservations(db, user_id=current_user.id)


@router.get("/restaurant/{restaurant_id}", response_model=List[ReservationOut])
def list_restaurant_reservations(
    restaurant_id: int,
    day: Optional[date] = Query(None, description="Format: YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_superuser),
):
    if not get_restaurant(db, restaurant_id=restaurant_id):
        raise HTTPException(status_code=404, detail="Restoran topilmadi.")
    return get_restaurant_reservations(db, restaurant_id=restaurant_id, day=day)


@router.patch("/{reservation_id}/status", response_model=ReservationOut)
def change_reservation_status(
    reservation_id: int,
    status_in: ReservationUpdateStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservation = get_reservation(db, reservation_id=reservation_id)
    if not reservation:
        raise HTTPException(status_code=404, detail="Bron topilmadi.")
    
    # Faqat o'zining bronini yoki admin o'zgartira olishi mumkin
    if reservation.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Ruxsat etilmagan.")

    # Bekor qilingan bron qayta tasdiqlansa, stol hali bo'shligini tekshiramiz
    lock_table(db, table_id=reservation.table_id)
    if (
        status_in.status == ReservationStatus.CONFIRMED
        and reservation.status != ReservationStatus.CONFIRMED
        and check_table_conflict(
            db,
            table_id=reservation.table_id,
            start_time=reservation.start_time,
            end_time=reservation.end_time,
        )
    ):
        raise HTTPException(status_code=400, detail="Bu vaqtda stol boshqa mijozga band qilingan.")

    return update_reservation_status(db, reservation=reservation, status=status_in.status)