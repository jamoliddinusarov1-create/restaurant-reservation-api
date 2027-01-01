from datetime import date, datetime, time, timedelta
from typing import Optional

from sqlalchemy import and_
from sqlalchemy.orm import Session
from app.models.reservation import Reservation, ReservationStatus
from app.models.table import Table
from app.schemas.reservation import ReservationCreate


def check_table_conflict(db: Session, table_id: int, start_time: datetime, end_time: datetime):
    """
    Berilgan stol ko'rsatilgan vaqt oralig'ida allaqachon band qilinganligini tekshiradi.
    Qoidaga ko'ra: yangi bronning start vaqti eskining end vaqtidan oldin tugasa 
    va yangining end vaqti eskining start vaqtidan keyin boshlansa - to'qnashuv bor.
    """
    conflict = db.query(Reservation).filter(
        Reservation.table_id == table_id,
        Reservation.status == ReservationStatus.CONFIRMED,
        and_(
            Reservation.start_time < end_time,
            Reservation.end_time > start_time
        )
    ).first()
    return conflict is not None


def get_reservation(db: Session, reservation_id: int):
    return db.query(Reservation).filter(Reservation.id == reservation_id).first()


def get_user_reservations(db: Session, user_id: int):
    return (
        db.query(Reservation)
        .filter(Reservation.user_id == user_id)
        .order_by(Reservation.start_time, Reservation.id)
        .all()
    )


def get_restaurant_reservations(
    db: Session, restaurant_id: int, day: Optional[date] = None
):
    query = (
        db.query(Reservation)
        .join(Reservation.table)
        .filter(Table.restaurant_id == restaurant_id)
    )
    if day is not None:
        start = datetime.combine(day, time.min)
        query = query.filter(
            Reservation.start_time < start + timedelta(days=1),
            Reservation.end_time > start,
        )
    return query.order_by(Reservation.start_time, Reservation.id).all()


def get_available_tables(
    db: Session,
    restaurant_id: int,
    start_time: datetime,
    end_time: datetime,
    guests: int = 1,
):
    """Sig'imi yetadigan bo'sh stollar, eng kichigi birinchi"""
    is_booked = Table.reservations.any(
        and_(
            Reservation.status == ReservationStatus.CONFIRMED,
            Reservation.start_time < end_time,
            Reservation.end_time > start_time,
        )
    )
    return (
        db.query(Table)
        .filter(Table.restaurant_id == restaurant_id, Table.seats >= guests, ~is_booked)
        .order_by(Table.seats, Table.id)
        .all()
    )


def create_reservation(db: Session, reservation_in: ReservationCreate, user_id: int):
    db_reservation = Reservation(
        user_id=user_id,
        table_id=reservation_in.table_id,
        start_time=reservation_in.start_time,
        end_time=reservation_in.end_time,
        status=ReservationStatus.CONFIRMED
    )
    db.add(db_reservation)
    db.commit()
    db.refresh(db_reservation)
    return db_reservation


def update_reservation_status(db: Session, reservation: Reservation, status: ReservationStatus):
    reservation.status = status
    db.commit()
    db.refresh(reservation)
    return reservation