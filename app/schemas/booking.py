from datetime import date as DateType
from datetime import time as TimeType

from pydantic import BaseModel, EmailStr, Field


class BookingCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    date: DateType
    time: TimeType


class BookingExtraction(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    date: DateType | None = None
    time: TimeType | None = None


class BookingResponse(BaseModel):
    booking_id: str
    name: str
    email: EmailStr
    date: DateType
    time: TimeType
    status: str