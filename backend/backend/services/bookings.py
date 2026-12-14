
from uuid import UUID
from fastapi import HTTPException
from datetime import timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from models import Booking
from repository.booking import BookingRepository
from repository.masters import MasterRepository
from repository.service import ServiceRepository
from repository.time_off import TimeOffRepository
from repository.working_hours import WorkingHoursRepository
from schemas.bookings import BookingCreate


class BookingService:
    def __init__(self,
                 session: AsyncSession,
                 booking_repo: BookingRepository,
                 working_hours_repo: WorkingHoursRepository,
                 time_off_repository: TimeOffRepository,
                 master_repo: MasterRepository,
                 service_repo: ServiceRepository
                 ):
        self.session = session
        self.booking_repo = booking_repo
        self.working_hours_repo = working_hours_repo
        self.time_off_repo = time_off_repository
        self.master_repo = master_repo
        self.service_repo = service_repo

    async def book(
            self,
            client_id: UUID,
            idempotency_key: UUID,
            body: BookingCreate
    ):
        master = await self.master_repo.get_by_id(body.master_id)
        if not master:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Master not found")
        service = await self.service_repo.get_by_id(body.service_id)
        if not service:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Service not found")

        if not any(s.id for s in master.services if service.id == s.id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Master does not habve to service")

        booking_end_time = body.starts_at + timedelta(minutes=service.duration_min)
        is_with_working_hours = await self.working_hours_repo.is_within_working_hours(
            master_id=master.id,
            start_time=body.starts_at,
            end_time=booking_end_time
        )

        if not is_with_working_hours:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Working hours not found")

        has_time_off = await self.time_off_repo.has_time_off_overlap(
            master_id=master.id,
            starts_at=body.starts_at,
            ends_at=booking_end_time
        )

        if has_time_off:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Working hours overlap with time off"
            )

        has_booking = await self.booking_repo.has_booking_overlap(
            master_id=master.id,
            start_at=body.starts_at,
            end_at=booking_end_time
        )
        if has_booking:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking overlap with time off"
            )

        booking = Booking(
            client_id=client_id,
            master_id=master.id,
            service_id=service.id,
            starts_at=body.starts_at,
            ends_at=booking_end_time,
            price=service.price,
            duration_min=service.duration_min,
            idempotency_key=idempotency_key,
        )

        await self.booking_repo.create(booking)
        await self.session.commit()

        return booking

    async def service_activate(self, booking_id: UUID):
        booking = await self.booking_repo.get_bookings_id(booking_id)
        if not booking:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
        booking.status = "confirmed"

    async def service_cancel(
            self,
            booking_id: UUID,

    ):
        booking = await self.booking_repo.get_bookings_id(booking_id)
        if not booking:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
        booking.status = "cancelled"
