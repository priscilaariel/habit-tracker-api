from __future__ import annotations

from app.exceptions import HabitNotFoundError
from app.models.habit import HabitCreate, HabitOut, HabitUpdate
from app.repositories.habit_repository import HabitRepository
from app.services.priority_advisor import PriorityAdvisor


class HabitService:
    def __init__(
        self,
        repository: HabitRepository,
        advisor: PriorityAdvisor,
    ) -> None:
        self._repo = repository
        self._advisor = advisor

    def _get_or_raise(self, habit_id: int) -> HabitOut:
        habit = self._repo.get_by_id(habit_id)
        if habit is None:
            raise HabitNotFoundError(habit_id)
        return habit

    def create(self, data: HabitCreate) -> HabitOut:
        return self._repo.create(data)

    def list(self) -> list[HabitOut]:
        return self._repo.list()

    def get(self, habit_id: int) -> HabitOut:
        return self._get_or_raise(habit_id)

    def update(self, habit_id: int, data: HabitUpdate) -> HabitOut:
        self._get_or_raise(habit_id)
        return self._repo.update(habit_id, data)  # type: ignore[return-value]

    def delete(self, habit_id: int) -> None:
        self._get_or_raise(habit_id)
        self._repo.delete(habit_id)

    def suggestions(self) -> list[HabitOut]:
        return self._advisor.suggest(self._repo.list())
