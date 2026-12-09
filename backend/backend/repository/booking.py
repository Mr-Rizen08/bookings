from datetime import datetime
from uuid import UUID
from sqlalchemy import select, or_, and_
from sqlalchemy.sql.functions import now

from models import Booking
from repository.base import BaseRepository




class BookingRepository(BaseRepository):
    async def create(self, booking: Booking):
        self.session.add(booking)
        await self.session.flush()

    async def get_by_user_id(self, user_id: UUID):
        stmt = (
            select(Booking).where(Booking.client_id == user_id)
                .order_by(Booking.expires_at).limit(5)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_bookings_id(self, booking_id: UUID ):
        stmt = select(Booking.id).where(Booking.id == booking_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def remove(self, booking: Booking):
        await self.session.delete(booking)
        await self.session.flush()

    async def has_booking_overlap(
            self,
            master_id: UUID,
            start_at: datetime,
            end_at: datetime,
    ):
        stmt = select(Booking.id).where(
            Booking.master_id == master_id,
            Booking.starts_at == start_at,
            Booking.ends_at == end_at,
            or_(
                Booking.status == "confirmed",
                    and_(
                        Booking.status == "pending",
                        or_(
                            Booking.expires_at.is_(None),
                            Booking.expires_at > now
                        )
                    )
            )
        )

        return bool(await self.session.scalar(select(stmt.exists())))