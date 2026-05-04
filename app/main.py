from datetime import datetime, timezone

from fastapi import FastAPI
from pydantic import BaseModel

from app.api.habit_routes import router as habits_router

app = FastAPI(
    title="Habit Tracker API",
    description="Micro-API para registrar, acompanhar e priorizar hábitos diários com IA.",
    version="0.1.0",
)

app.include_router(habits_router)


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    """Verifica se a API está operacional."""
    return HealthResponse(
        status="ok",
        timestamp=datetime.now(tz=timezone.utc),
    )
