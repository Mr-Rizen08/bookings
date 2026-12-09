from datetime import datetime
from uuid import UUID

from sqlalchemy import select

from models import TimeOff
from repository.base import BaseRepository
from schemas.time_off import TimeOffFilter


class TimeOffRepository(
    BaseRepository
):
    async def add_time_off(self, time_off: TimeOff):
        self.session.add(time_off)
        await self.session.flush()

    async def list_by_master(self, master_id: UUID, filters: TimeOffFilter):

        stmt = select(TimeOff).where(TimeOff.master_id == master_id)

        if filters.from_at:
            stmt = stmt.where(TimeOff.starts_at > filters.from_at)
        if filters.to_at:
            stmt = stmt.where(TimeOff.starts_at < filters.to_at)

        result = await self.session.execute(stmt)
        return result.scalars().all()


    async def remove(self, time_off: TimeOff):
        await self.session.delete(time_off)
        await self.session.flush()

    async def get_by_id(self, time_off_id: UUID) -> TimeOff | None:
        stmt = select(TimeOff).where(TimeOff.id == time_off_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def has_time_off_overlap(
            self,
            master_id: UUID,
            starts_at: datetime,
            ends_at: datetime,
    ) -> bool:
        stmt = select(TimeOff).where(
            TimeOff.master_id == master_id,
            TimeOff.starts_at > starts_at,
            TimeOff.starts_at < ends_at,
        )
        return bool(await self.session.scalar(select(stmt.exists())))
