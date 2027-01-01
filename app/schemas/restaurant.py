from typing import Optional
from pydantic import BaseModel, ConfigDict, field_validator


class RestaurantBase(BaseModel):
    name: str
    description: Optional[str] = None
    address: str
    phone_number: Optional[str] = None


class RestaurantCreate(RestaurantBase):
    pass


class RestaurantUpdate(RestaurantBase):
    name: Optional[str] = None
    address: Optional[str] = None

    # Maydonni yubormaslik mumkin, lekin bu ikkisini null qilib bo'lmaydi
    @field_validator("name", "address")
    @classmethod
    def not_null(cls, value):
        if value is None:
            raise ValueError("Bu maydon bo'sh bo'lishi mumkin emas")
        return value


class RestaurantOut(RestaurantBase):
    id: int

    model_config = ConfigDict(from_attributes=True)