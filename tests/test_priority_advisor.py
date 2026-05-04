from datetime import datetime, time, timezone
from unittest.mock import MagicMock, patch

import pytest

from app.models.habit import HabitOut, HabitStatus, Weekday
from app.services.priority_advisor import PriorityAdvisor, _llm_suggest, _score

# Segunda-feira, 10:00 UTC — base fixa para todos os testes de tempo
MONDAY_10H = datetime(2026, 5, 4, 10, 0, 0, tzinfo=timezone.utc)


def make_habit(
    habit_id: int,
    name: str,
    status: HabitStatus = HabitStatus.PENDING,
    weekdays: list[Weekday] | None = None,
    execution_time: time | None = None,
) -> HabitOut:
    return HabitOut(
        id=habit_id,
        name=name,
        description=None,
        status=status,
        weekdays=weekdays or [],
        execution_time=execution_time,
        created_at=MONDAY_10H,
    )


# ---------------------------------------------------------------------------
# Heurística — pontuação por nível
# ---------------------------------------------------------------------------

def test_score_alto_pending_hoje_e_dentro_da_hora() -> None:
    habit = make_habit(
        1, "Água",
        status=HabitStatus.PENDING,
        weekdays=[Weekday.MONDAY],
        execution_time=time(10, 30),  # 30 min à frente de MONDAY_10H
    )
    assert _score(habit, MONDAY_10H) == 23  # 10 + 5 + 8


def test_score_medio_pending_e_agendado_hoje_sem_horario() -> None:
    habit = make_habit(
        2, "Leitura",
        status=HabitStatus.PENDING,
        weekdays=[Weekday.MONDAY],
    )
    assert _score(habit, MONDAY_10H) == 15  # 10 + 5


def test_score_baixo_done_sem_agendamento() -> None:
    habit = make_habit(
        3, "Exercício",
        status=HabitStatus.DONE,
        weekdays=[],
    )
    assert _score(habit, MONDAY_10H) == 0


def test_score_nao_soma_horario_fora_da_janela_de_60_min() -> None:
    habit = make_habit(
        4, "Meditação",
        status=HabitStatus.PENDING,
        execution_time=time(12, 0),  # 120 min à frente
    )
    assert _score(habit, MONDAY_10H) == 10  # só +10, sem +8


def test_score_nao_soma_dia_que_nao_e_hoje() -> None:
    habit = make_habit(
        5, "Yoga",
        status=HabitStatus.PENDING,
        weekdays=[Weekday.FRIDAY],
    )
    assert _score(habit, MONDAY_10H) == 10  # sexta != segunda


# ---------------------------------------------------------------------------
# Ordenação pela heurística local
# ---------------------------------------------------------------------------

def test_suggest_ordena_do_maior_para_menor_score() -> None:
    baixo = make_habit(1, "Baixo", status=HabitStatus.DONE)
    medio = make_habit(2, "Médio", status=HabitStatus.PENDING)
    alto = make_habit(
        3, "Alto",
        status=HabitStatus.PENDING,
        weekdays=[Weekday.MONDAY],
        execution_time=time(10, 30),
    )

    with patch("app.services.priority_advisor.datetime") as mock_dt:
        mock_dt.now.return_value = MONDAY_10H
        result = PriorityAdvisor().suggest([baixo, medio, alto])

    assert [h.id for h in result] == [3, 2, 1]


def test_suggest_lista_vazia_retorna_vazia() -> None:
    assert PriorityAdvisor().suggest([]) == []


def test_suggest_sem_api_key_usa_heuristica_local(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    pendente = make_habit(1, "Pendente", status=HabitStatus.PENDING)
    feito = make_habit(2, "Feito", status=HabitStatus.DONE)

    with patch("app.services.priority_advisor.datetime") as mock_dt:
        mock_dt.now.return_value = MONDAY_10H
        result = PriorityAdvisor().suggest([feito, pendente])

    assert result[0].id == 1  # pendente tem score maior


# ---------------------------------------------------------------------------
# Fallback quando LLM falha
# ---------------------------------------------------------------------------

def test_suggest_usa_fallback_quando_llm_lanca_excecao(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key")

    pendente = make_habit(1, "Pendente", status=HabitStatus.PENDING)
    feito = make_habit(2, "Feito", status=HabitStatus.DONE)

    with patch("app.services.priority_advisor._llm_suggest", side_effect=RuntimeError("timeout")):
        with patch("app.services.priority_advisor.datetime") as mock_dt:
            mock_dt.now.return_value = MONDAY_10H
            result = PriorityAdvisor().suggest([feito, pendente])

    assert result[0].id == 1  # fallback local ordena corretamente


def test_suggest_usa_llm_quando_api_key_presente(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key")

    h1 = make_habit(1, "Hábito 1")
    h2 = make_habit(2, "Hábito 2")

    llm_order = [h2, h1]  # LLM inverte a ordem

    with patch("app.services.priority_advisor._llm_suggest", return_value=llm_order) as mock_llm:
        result = PriorityAdvisor().suggest([h1, h2])

    mock_llm.assert_called_once()
    assert [h.id for h in result] == [2, 1]


# ---------------------------------------------------------------------------
# _llm_suggest — parsing direto da resposta Claude
# ---------------------------------------------------------------------------

def _mock_anthropic_response(text: str) -> MagicMock:
    message = MagicMock()
    message.content[0].text = text
    client = MagicMock()
    client.messages.create.return_value = message
    return client


def test_llm_suggest_ordena_por_ids_retornados(monkeypatch: pytest.MonkeyPatch) -> None:
    h1 = make_habit(1, "A")
    h2 = make_habit(2, "B")
    h3 = make_habit(3, "C")

    mock_client = _mock_anthropic_response("[3, 1, 2]")

    with patch("anthropic.Anthropic", return_value=mock_client):
        result = _llm_suggest([h1, h2, h3], "fake-key")

    assert [h.id for h in result] == [3, 1, 2]


def test_llm_suggest_appends_ids_ausentes_no_final(monkeypatch: pytest.MonkeyPatch) -> None:
    h1 = make_habit(1, "A")
    h2 = make_habit(2, "B")
    h3 = make_habit(3, "C")

    # LLM retorna apenas 2 dos 3 IDs
    mock_client = _mock_anthropic_response("[3, 1]")

    with patch("anthropic.Anthropic", return_value=mock_client):
        result = _llm_suggest([h1, h2, h3], "fake-key")

    assert result[0].id == 3
    assert result[1].id == 1
    assert result[2].id == 2  # ausente appended ao final


def test_llm_suggest_levanta_excecao_com_json_invalido() -> None:
    mock_client = _mock_anthropic_response("resposta inválida")

    with patch("anthropic.Anthropic", return_value=mock_client):
        with pytest.raises(Exception):
            _llm_suggest([make_habit(1, "A")], "fake-key")
