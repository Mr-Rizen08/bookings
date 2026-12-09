from datetime import datetime, timezone
from typing import Any, Self
from uuid import UUID

from pydantic import BaseModel, field_validator


class BookingCreate(BaseModel):
    master_id: UUID
    service_id: UUID
    starts_at: datetime

    @field_validator("starts_at")
    @classmethod
    def validate_starts_at(cls, v: datetime) -> datetime:
        now = datetime.now(tz=timezone.utc)
        if v <= now:
            raise ValueError("starts_at must be less than now or equal")
        return v
