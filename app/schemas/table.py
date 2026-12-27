from pydantic import BaseModel, Field


class TableBase(BaseModel):
    table_number: str
    seats: int


class TableCreate(TableBase):
    seats: int = Field(gt=0)
    restaurant_id: int


class TableOut(TableBase):
    id: int
    restaurant_id: int

    class Config:
        from_attributes = True