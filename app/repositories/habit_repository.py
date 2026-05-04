from dataclasses import dataclass
from datetime import datetime, time, timezone
from typing import Optional

from app.models.habit import HabitCreate, HabitOut, HabitStatus, HabitUpdate, Weekday


@dataclass
class _HabitRecord:
    id: int
    name: str
    description: Optional[str]
    status: HabitStatus
    execution_time: Optional[time]
    weekdays: list[Weekday]
    created_at: datetime


def _to_out(record: _HabitRecord) -> HabitOut:
    return HabitOut.model_validate(record)


class HabitRepository:
    def __init__(self) -> None:
        self._store: dict[int, _HabitRecord] = {}
        self._next_id: int = 1

    def create(self, data: HabitCreate) -> HabitOut:
        record = _HabitRecord(
            id=self._next_id,
            name=data.name,
            description=data.description,
            status=HabitStatus.PENDING,
            execution_time=data.execution_time,
            weekdays=list(data.weekdays),
            created_at=datetime.now(tz=timezone.utc),
        )
        self._store[record.id] = record
        self._next_id += 1
        return _to_out(record)

    def list(self) -> list[HabitOut]:
        return [_to_out(r) for r in self._store.values()]

    def get_by_id(self, habit_id: int) -> Optional[HabitOut]:
        record = self._store.get(habit_id)
        return _to_out(record) if record else None

    def update(self, habit_id: int, data: HabitUpdate) -> Optional[HabitOut]:
        record = self._store.get(habit_id)
        if record is None:
            return None

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(record, field, value)

        return _to_out(record)

    def delete(self, habit_id: int) -> bool:
        if habit_id not in self._store:
            return False
        del self._store[habit_id]
        return True
