from uuid import UUID

from fastapi import APIRouter

from dependencies.auth import CurrentMasterDep
from dependencies.masters import MasterServiceDep
from schemas.masters import MasterUpdate
from schemas.time_off import TimeOffRead, TimeOffSchema, TimeOffFilter
from schemas.working_schema import WorkingHoursSchema
from services.time_off import TimeOffService
from services.working_hours import WorkingHoursService

router = APIRouter(
    prefix="/masters",
    tags=["masters"],
)



@router.get(
    "/me/bookings"
)
async def get_my_bookings():
    pass




@router.post(
    "/me/bookings/{booking_id}/complete"
)
async def complete_booking():
    pass




@router.get(
    "/me/working-hours",
    response_model=WorkingHoursSchema
)
async def get_working_hours(
        master: CurrentMasterDep,
        service: WorkingHoursService
):
    return await service.get_master_working_hours(master.id)



@router.patch(
    "/me/working-hours"
)
async def update_working_hours(
        master: CurrentMasterDep,
        body: WorkingHoursSchema,
        service: WorkingHoursService
):
    await service.update_working_hours(master.id, body)




@router.get(
    "/me/time-off",
    response_model=list[TimeOffRead]
)
async def get_time_off():
   pass


@router.post(
    "/me/time-off"
)
async def create_time_off(
        service: TimeOffService,
        body: TimeOffSchema,
        master: CurrentMasterDep
):
    time = await service.create_time_off(body=body, master_id=master.id)
    return time


@router.delete(
    "/me/time-off/{time_off_id}"
)
async def delete_time_off(
        service: TimeOffService,
        time_off_id: UUID,
        current_master: CurrentMasterDep

):
    await service.remove_time_off(time_off_id=time_off_id, master_id=current_master.id)


@router.get("/me")
async def get_me(
        current_master: CurrentMasterDep
):
    return current_master


@router.patch("/me")
async def patch_me(
        current_master: CurrentMasterDep,
        body: MasterUpdate,
        service: MasterServiceDep
):
    await service.master_update(current_master.id, body)