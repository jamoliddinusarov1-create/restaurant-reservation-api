from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.core.timezone import LocalDatetime
from app.models.reservation import ReservationStatus


class ReservationCreate(BaseModel):
    table_id: int
    start_time: LocalDatetime
    end_time: LocalDatetime


class ReservationUpdateStatus(BaseModel):
    status: ReservationStatus


class ReservationOut(BaseModel):
    id: int
    user_id: int
    table_id: int
    start_time: datetime
    end_time: datetime
    status: ReservationStatus

    model_config = ConfigDict(from_attributes=True)