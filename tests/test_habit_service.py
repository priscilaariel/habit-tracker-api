import pytest

from app.models.habit import HabitCreate, HabitStatus, HabitUpdate, Weekday
from app.repositories.habit_repository import HabitRepository
from app.services.habit_service import HabitNotFoundError, HabitService
from app.services.priority_advisor import PriorityAdvisor


@pytest.fixture()
def service() -> HabitService:
    return HabitService(
        repository=HabitRepository(),
        advisor=PriorityAdvisor(),
    )


@pytest.fixture()
def habit_data() -> HabitCreate:
    return HabitCreate(
        name="Beber água",
        description="2 litros por dia",
        weekdays=[Weekday.MONDAY, Weekday.WEDNESDAY, Weekday.FRIDAY],
    )


# ---------------------------------------------------------------------------
# Criação
# ---------------------------------------------------------------------------

def test_create_retorna_habito_com_id(service: HabitService, habit_data: HabitCreate) -> None:
    habit = service.create(habit_data)
    assert habit.id == 1
    assert habit.name == habit_data.name


def test_create_status_inicial_e_pending(service: HabitService, habit_data: HabitCreate) -> None:
    habit = service.create(habit_data)
    assert habit.status == HabitStatus.PENDING


def test_create_ids_incrementais(service: HabitService, habit_data: HabitCreate) -> None:
    primeiro = service.create(habit_data)
    segundo = service.create(HabitCreate(name="Leitura"))
    assert segundo.id == primeiro.id + 1


# ---------------------------------------------------------------------------
# Listagem
# ---------------------------------------------------------------------------

def test_list_retorna_lista_vazia_sem_habitos(service: HabitService) -> None:
    assert service.list() == []


def test_list_retorna_todos_os_habitos_criados(service: HabitService, habit_data: HabitCreate) -> None:
    service.create(habit_data)
    service.create(HabitCreate(name="Exercício"))
    assert len(service.list()) == 2


# ---------------------------------------------------------------------------
# Busca por ID
# ---------------------------------------------------------------------------

def test_get_retorna_habito_correto(service: HabitService, habit_data: HabitCreate) -> None:
    criado = service.create(habit_data)
    encontrado = service.get(criado.id)
    assert encontrado.id == criado.id
    assert encontrado.name == criado.name


def test_get_levanta_erro_para_id_inexistente(service: HabitService) -> None:
    with pytest.raises(HabitNotFoundError):
        service.get(999)


# ---------------------------------------------------------------------------
# Atualização
# ---------------------------------------------------------------------------

def test_update_altera_nome(service: HabitService, habit_data: HabitCreate) -> None:
    criado = service.create(habit_data)
    atualizado = service.update(criado.id, HabitUpdate(name="Meditar"))
    assert atualizado.name == "Meditar"


def test_update_marca_status_como_done(service: HabitService, habit_data: HabitCreate) -> None:
    criado = service.create(habit_data)
    atualizado = service.update(criado.id, HabitUpdate(status=HabitStatus.DONE))
    assert atualizado.status == HabitStatus.DONE


def test_update_nao_altera_campos_ausentes(service: HabitService, habit_data: HabitCreate) -> None:
    criado = service.create(habit_data)
    atualizado = service.update(criado.id, HabitUpdate(name="Novo nome"))
    assert atualizado.description == habit_data.description


def test_update_levanta_erro_para_id_inexistente(service: HabitService) -> None:
    with pytest.raises(HabitNotFoundError):
        service.update(999, HabitUpdate(name="X"))


# ---------------------------------------------------------------------------
# Exclusão
# ---------------------------------------------------------------------------

def test_delete_remove_habito(service: HabitService, habit_data: HabitCreate) -> None:
    criado = service.create(habit_data)
    service.delete(criado.id)
    with pytest.raises(HabitNotFoundError):
        service.get(criado.id)


def test_delete_levanta_erro_para_id_inexistente(service: HabitService) -> None:
    with pytest.raises(HabitNotFoundError):
        service.delete(999)


def test_delete_nao_afeta_outros_habitos(service: HabitService, habit_data: HabitCreate) -> None:
    primeiro = service.create(habit_data)
    segundo = service.create(HabitCreate(name="Exercício"))
    service.delete(primeiro.id)
    assert len(service.list()) == 1
    assert service.list()[0].id == segundo.id
