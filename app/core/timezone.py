from datetime import datetime
from typing import Annotated
from zoneinfo import ZoneInfo

from pydantic import AfterValidator

from app.core.config import settings


def to_local(value: datetime) -> datetime:
    """
    Vaqtni restoran mintaqasiga o'tkazib, mintaqa belgisini olib tashlaydi.
    Mintaqasiz kelgan vaqt allaqachon mahalliy vaqt deb hisoblanadi.
    """
    if value.tzinfo is None:
        return value
    return value.astimezone(ZoneInfo(settings.TIMEZONE)).replace(tzinfo=None)


def local_now() -> datetime:
    return datetime.now(ZoneInfo(settings.TIMEZONE)).replace(tzinfo=None)


# So'rovdagi vaqtlar shu tur orqali bir xil ko'rinishga keltiriladi
LocalDatetime = Annotated[datetime, AfterValidator(to_local)]
