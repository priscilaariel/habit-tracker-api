from datetime import datetime, time
from enum import IntEnum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from enum import Enum


class HabitStatus(str, Enum):
    """Estado de execução do hábito no dia."""

    PENDING = "pending"
    DONE = "done"


class Weekday(IntEnum):
    """Dias da semana (compatível com datetime.weekday())."""

    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6


class HabitCreate(BaseModel):
    """Payload para criação de um hábito."""

    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    execution_time: Optional[time] = Field(default=None)
    weekdays: list[Weekday] = Field(default_factory=list)


class HabitUpdate(BaseModel):
    """Payload para atualização parcial de um hábito."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    status: Optional[HabitStatus] = None
    execution_time: Optional[time] = None
    weekdays: Optional[list[Weekday]] = None


class HabitOut(BaseModel):
    """Representação de um hábito retornado pela API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: Optional[str]
    status: HabitStatus
    execution_time: Optional[time]
    weekdays: list[Weekday]
    created_at: datetime
