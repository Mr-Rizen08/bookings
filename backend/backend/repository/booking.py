from uuid import UUID
from sqlalchemy import select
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