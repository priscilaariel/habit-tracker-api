from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.exceptions import HabitNotFoundError
from app.models.habit import HabitCreate, HabitOut, HabitUpdate
from app.repositories.habit_repository import HabitRepository
from app.services.habit_service import HabitService
from app.services.priority_advisor import PriorityAdvisor

router = APIRouter(prefix="/habits", tags=["Habits"])

_repository = HabitRepository()
_advisor = PriorityAdvisor()


def _get_service() -> HabitService:
    return HabitService(repository=_repository, advisor=_advisor)


ServiceDep = Annotated[HabitService, Depends(_get_service)]


def _404(habit_id: int) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Hábito {habit_id} não encontrado.",
    )


@router.post("", response_model=HabitOut, status_code=status.HTTP_201_CREATED)
def create_habit(data: HabitCreate, service: ServiceDep) -> HabitOut:
    return service.create(data)


@router.get("", response_model=list[HabitOut])
def list_habits(service: ServiceDep) -> list[HabitOut]:
    return service.list()


@router.get("/suggestions", response_model=list[HabitOut])
def get_suggestions(service: ServiceDep) -> list[HabitOut]:
    return service.suggestions()


@router.get("/{habit_id}", response_model=HabitOut)
def get_habit(habit_id: int, service: ServiceDep) -> HabitOut:
    try:
        return service.get(habit_id)
    except HabitNotFoundError:
        raise _404(habit_id)


@router.put("/{habit_id}", response_model=HabitOut)
def update_habit(habit_id: int, data: HabitUpdate, service: ServiceDep) -> HabitOut:
    try:
        return service.update(habit_id, data)
    except HabitNotFoundError:
        raise _404(habit_id)


@router.delete("/{habit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_habit(habit_id: int, service: ServiceDep) -> None:
    try:
        service.delete(habit_id)
    except HabitNotFoundError:
        raise _404(habit_id)
