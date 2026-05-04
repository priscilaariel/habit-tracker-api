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


@pytest.fixture()
def created_habit(client: TestClient) -> dict:
    response = client.post("/habits", json={"name": "Beber água", "description": "2 litros"})
    return response.json()


# ---------------------------------------------------------------------------
# POST /habits
# ---------------------------------------------------------------------------

def test_criar_habito_retorna_201(client: TestClient) -> None:
    response = client.post("/habits", json={"name": "Leitura"})
    assert response.status_code == 201


def test_criar_habito_retorna_dados_corretos(client: TestClient) -> None:
    response = client.post("/habits", json={"name": "Exercício", "description": "30 min"})
    body = response.json()
    assert body["name"] == "Exercício"
    assert body["description"] == "30 min"
    assert body["status"] == "pending"
    assert "id" in body
    assert "created_at" in body


def test_criar_habito_sem_nome_retorna_422(client: TestClient) -> None:
    response = client.post("/habits", json={"description": "sem nome"})
    assert response.status_code == 422


def test_criar_habito_com_nome_vazio_retorna_422(client: TestClient) -> None:
    response = client.post("/habits", json={"name": ""})
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# GET /habits
# ---------------------------------------------------------------------------

def test_listar_habitos_retorna_200(client: TestClient) -> None:
    response = client.get("/habits")
    assert response.status_code == 200


def test_listar_habitos_vazio_retorna_lista_vazia(client: TestClient) -> None:
    response = client.get("/habits")
    assert response.json() == []


def test_listar_habitos_retorna_todos_criados(client: TestClient) -> None:
    client.post("/habits", json={"name": "Hábito 1"})
    client.post("/habits", json={"name": "Hábito 2"})
    response = client.get("/habits")
    assert len(response.json()) == 2


# ---------------------------------------------------------------------------
# GET /habits/{id}
# ---------------------------------------------------------------------------

def test_buscar_habito_por_id_retorna_200(client: TestClient, created_habit: dict) -> None:
    response = client.get(f"/habits/{created_habit['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created_habit["id"]


def test_buscar_habito_id_inexistente_retorna_404(client: TestClient) -> None:
    response = client.get("/habits/999")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# PUT /habits/{id}
# ---------------------------------------------------------------------------

def test_atualizar_habito_retorna_200(client: TestClient, created_habit: dict) -> None:
    response = client.put(f"/habits/{created_habit['id']}", json={"name": "Novo nome"})
    assert response.status_code == 200
    assert response.json()["name"] == "Novo nome"


def test_atualizar_status_para_done(client: TestClient, created_habit: dict) -> None:
    response = client.put(f"/habits/{created_habit['id']}", json={"status": "done"})
    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_atualizar_habito_id_inexistente_retorna_404(client: TestClient) -> None:
    response = client.put("/habits/999", json={"name": "X"})
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# DELETE /habits/{id}
# ---------------------------------------------------------------------------

def test_deletar_habito_retorna_204(client: TestClient, created_habit: dict) -> None:
    response = client.delete(f"/habits/{created_habit['id']}")
    assert response.status_code == 204


def test_deletar_habito_remove_da_listagem(client: TestClient, created_habit: dict) -> None:
    client.delete(f"/habits/{created_habit['id']}")
    response = client.get("/habits")
    assert response.json() == []


def test_deletar_habito_id_inexistente_retorna_404(client: TestClient) -> None:
    response = client.delete("/habits/999")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# GET /habits/suggestions
# ---------------------------------------------------------------------------

def test_suggestions_retorna_200(client: TestClient) -> None:
    response = client.get("/habits/suggestions")
    assert response.status_code == 200


def test_suggestions_retorna_lista(client: TestClient) -> None:
    client.post("/habits", json={"name": "Hábito A"})
    client.post("/habits", json={"name": "Hábito B"})
    response = client.get("/habits/suggestions")
    assert isinstance(response.json(), list)
    assert len(response.json()) == 2


# ---------------------------------------------------------------------------
# GET /health
# ---------------------------------------------------------------------------

def test_health_retorna_200(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200


def test_health_retorna_status_ok(client: TestClient) -> None:
    response = client.get("/health")
    assert response.json()["status"] == "ok"


def test_health_retorna_timestamp_utc(client: TestClient) -> None:
    response = client.get("/health")
    body = response.json()
    assert "timestamp" in body
    assert body["timestamp"].endswith("+00:00") or body["timestamp"].endswith("Z")
