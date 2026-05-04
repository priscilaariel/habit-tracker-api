import json
import logging
import os
from datetime import datetime, timezone

from app.models.habit import HabitOut, HabitStatus, Weekday

logger = logging.getLogger(__name__)

_LLM_TIMEOUT = 5.0
_LLM_MODEL = "claude-haiku-4-5-20251001"


def _score(habit: HabitOut, now: datetime) -> int:
    score = 0
    if habit.status == HabitStatus.PENDING:
        score += 10
    today: Weekday = Weekday(now.weekday())
    if today in habit.weekdays:
        score += 5
    if habit.execution_time is not None:
        minutes_until = (
            habit.execution_time.hour * 60 + habit.execution_time.minute
        ) - (now.hour * 60 + now.minute)
        if 0 <= minutes_until <= 60:
            score += 8
    return score


def _local_suggest(habits: list[HabitOut]) -> list[HabitOut]:
    now = datetime.now(tz=timezone.utc)
    return sorted(habits, key=lambda h: _score(h, now), reverse=True)


def _build_prompt(habits: list[HabitOut]) -> str:
    lines = [
        "Ordene os hábitos abaixo por prioridade de execução agora.",
        "Retorne APENAS um array JSON com os IDs na ordem sugerida. Exemplo: [3,1,2]",
        "",
    ]
    for h in habits:
        days = [Weekday(d).name for d in h.weekdays]
        lines.append(
            f"- id={h.id} nome={h.name!r} status={h.status.value}"
            f" horario={h.execution_time} dias={days}"
        )
    return "\n".join(lines)


def _llm_suggest(habits: list[HabitOut], api_key: str) -> list[HabitOut]:
    try:
        import anthropic
    except ImportError as exc:
        raise RuntimeError("pacote 'anthropic' não instalado") from exc

    client = anthropic.Anthropic(api_key=api_key, timeout=_LLM_TIMEOUT)
    message = client.messages.create(
        model=_LLM_MODEL,
        max_tokens=256,
        messages=[{"role": "user", "content": _build_prompt(habits)}],
    )

    raw = message.content[0].text.strip()
    ordered_ids: list[int] = json.loads(raw)

    index = {h.id: h for h in habits}
    reordered = [index[i] for i in ordered_ids if i in index]

    missing = [h for h in habits if h.id not in {i for i in ordered_ids}]
    return reordered + missing


class PriorityAdvisor:
    def suggest(self, habits: list[HabitOut]) -> list[HabitOut]:
        if not habits:
            return []

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if api_key:
            try:
                return _llm_suggest(habits, api_key)
            except Exception as exc:
                logger.warning("LLM indisponível, usando heurística local: %s", exc)

        return _local_suggest(habits)
