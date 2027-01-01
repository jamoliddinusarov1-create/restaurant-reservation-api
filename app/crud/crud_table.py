from sqlalchemy.orm import Session
from app.models.table import Table
from app.schemas.table import TableCreate


def get_table(db: Session, table_id: int):
    return db.query(Table).filter(Table.id == table_id).first()


def lock_table(db: Session, table_id: int):
    """
    Stolni tranzaksiya tugaguncha qulflaydi. Bir stolga bir lahzada kelgan
    so'rovlar navbat bilan tekshiriladi, aks holda ikkalasi ham uni bo'sh deb ko'radi.
    """
    return db.query(Table).filter(Table.id == table_id).with_for_update().first()


def get_tables_by_restaurant(db: Session, restaurant_id: int):
    return (
        db.query(Table)
        .filter(Table.restaurant_id == restaurant_id)
        .order_by(Table.id)
        .all()
    )


def get_table_by_number(db: Session, restaurant_id: int, table_number: str):
    return (
        db.query(Table)
        .filter(
            Table.restaurant_id == restaurant_id,
            Table.table_number == table_number,
        )
        .first()
    )


def create_table(db: Session, table_in: TableCreate):
    db_table = Table(
        table_number=table_in.table_number,
        seats=table_in.seats,
        restaurant_id=table_in.restaurant_id,
    )
    db.add(db_table)
    db.commit()
    db.refresh(db_table)
    return db_table