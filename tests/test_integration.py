"""
Testes de integração end-to-end: exercitam todas as camadas (rota → service →
repository) sem mocks, simulando fluxos reais de uso da API.
"""
import pytest
from fastapi.testclient import TestClient

from app.api.habit_routes import _get_service
from app.main import app
from app.repositories.habit_repository import HabitRepository
from app.services.habit_service import HabitService
from app.services.priority_advisor import PriorityAdvisor


@pytest.fixture()
def client() -> TestClient:
    service = HabitService(
        repository=HabitRepository(),
        advisor=PriorityAdvisor(),
    )
    app.dependency_overrides[_get_service] = lambda: service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Fluxo completo: criar → buscar → atualizar → deletar
# ---------------------------------------------------------------------------

def test_fluxo_crud_completo(client: TestClient) -> None:
    # Criação
    r = client.post("/habits", json={"name": "Meditar", "description": "10 min"})
    assert r.status_code == 201
    habit_id = r.json()["id"]

    # Leitura
    r = client.get(f"/habits/{habit_id}")
    assert r.status_code == 200
    assert r.json()["name"] == "Meditar"

    # Atualização de nome
    r = client.put(f"/habits/{habit_id}", json={"name": "Meditar 15 min"})
    assert r.status_code == 200
    assert r.json()["name"] == "Meditar 15 min"

    # Marcação como concluído
    r = client.put(f"/habits/{habit_id}", json={"status": "done"})
    assert r.status_code == 200
    assert r.json()["status"] == "done"

    # Exclusão
    r = client.delete(f"/habits/{habit_id}")
    assert r.status_code == 204

    # Confirma ausência
    r = client.get(f"/habits/{habit_id}")
    assert r.status_code == 404


# ---------------------------------------------------------------------------
# Fluxo de listagem com múltiplos hábitos
# ---------------------------------------------------------------------------

def test_listagem_reflete_estado_apos_criacao_e_exclusao(client: TestClient) -> None:
    ids = []
    for nome in ["Água", "Exercício", "Leitura"]:
        r = client.post("/habits", json={"name": nome})
        ids.append(r.json()["id"])

    assert len(client.get("/habits").json()) == 3

    client.delete(f"/habits/{ids[1]}")

    habitos = client.get("/habits").json()
    assert len(habitos) == 2
    assert all(h["id"] != ids[1] for h in habitos)


# ---------------------------------------------------------------------------
# Fluxo de sugestões reflete status atualizado
# ---------------------------------------------------------------------------

def test_suggestions_ordena_pendentes_antes_de_concluidos(client: TestClient) -> None:
    r1 = client.post("/habits", json={"name": "Hábito A"})
    r2 = client.post("/habits", json={"name": "Hábito B"})

    # Marca o primeiro como done
    client.put(f"/habits/{r1.json()['id']}", json={"status": "done"})

    sugestoes = client.get("/habits/suggestions").json()
    assert sugestoes[0]["id"] == r2.json()["id"]   # pendente tem prioridade
    assert sugestoes[1]["status"] == "done"


# ---------------------------------------------------------------------------
# Consistência de IDs após exclusões intercaladas
# ---------------------------------------------------------------------------

def test_ids_nao_sao_reutilizados_apos_exclusao(client: TestClient) -> None:
    id_a = client.post("/habits", json={"name": "A"}).json()["id"]
    client.delete(f"/habits/{id_a}")
    id_b = client.post("/habits", json={"name": "B"}).json()["id"]

    assert id_b != id_a
    assert client.get(f"/habits/{id_a}").status_code == 404
    assert client.get(f"/habits/{id_b}").status_code == 200
