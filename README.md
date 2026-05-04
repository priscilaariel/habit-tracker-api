# Habit Tracker API

Micro-API REST em Python para registrar, acompanhar e priorizar hábitos diários com auxílio de inteligência artificial.

---

## Objetivo

Permitir que usuários criem hábitos (ex: beber água, exercício, leitura), marquem status de conclusão ao longo do dia e recebam sugestões de priorização geradas automaticamente — via heurística local ou pela Anthropic Claude API quando disponível.

---

## Stack

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.11 |
| Framework | FastAPI 0.115 |
| Validação | Pydantic v2 |
| Persistência | In-memory (MVP) |
| IA / Priorização | Anthropic Claude API (opcional) |
| Testes | Pytest 8.3 |
| Documentação | Swagger UI embutido |

---

## Instalação

### Pré-requisitos

- Python 3.11 (`python --version` para confirmar)
- Git

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/habit-tracker-api.git
cd habit-tracker-api
```

### 2. Crie e ative o ambiente virtual

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Ou via Makefile:

```bash
make install
```

### 4. Configure as variáveis de ambiente

```bash
# Linux / macOS
cp .env.example .env

# Windows
Copy-Item .env.example .env
```

Edite o `.env`:

```env
# Opcional — sem esta chave a priorização usa heurística local
ANTHROPIC_API_KEY=sk-ant-...
```

---

## Execução

```bash
make run
# ou: python -m uvicorn app.main:app --reload
```

| Recurso | URL |
|---|---|
| API | http://localhost:8000 |
| Swagger UI (interativo) | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |

> O Swagger UI em `/docs` permite explorar e testar todos os endpoints diretamente no navegador, sem instalar nenhuma ferramenta adicional.

---

## Testes

```bash
make test
# ou: python -m pytest tests/ -v
```

A suíte cobre 51 casos distribuídos em quatro arquivos:

| Arquivo | Foco | Casos |
|---|---|---|
| `tests/test_habit_service.py` | CRUD via service, erros de ID inexistente | 14 |
| `tests/test_habit_routes.py` | Status HTTP, health check, isolamento por teste | 20 |
| `tests/test_priority_advisor.py` | Pontuação por nível, ordenação, fallback LLM, parsing Claude | 13 |
| `tests/test_integration.py` | Fluxos end-to-end sem mocks | 4 |

O repositório é isolado por teste via `app.dependency_overrides`, garantindo ausência de estado global entre casos.

---

## Endpoints

| Método | Rota | Descrição | Status |
|---|---|---|---|
| `POST` | `/habits` | Cria um hábito | 201 |
| `GET` | `/habits` | Lista todos os hábitos | 200 |
| `GET` | `/habits/{id}` | Detalha um hábito | 200 / 404 |
| `PUT` | `/habits/{id}` | Atualiza campos do hábito | 200 / 404 |
| `DELETE` | `/habits/{id}` | Remove um hábito | 204 / 404 |
| `GET` | `/habits/suggestions` | Sugestões de priorização por IA | 200 |
| `GET` | `/health` | Status da API | 200 |

### Exemplo — criar hábito

```bash
curl -X POST http://localhost:8000/habits \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Beber água",
    "description": "2 litros por dia",
    "execution_time": "08:00:00",
    "weekdays": [0, 1, 2, 3, 4]
  }'
```

### Exemplo — marcar como realizado

```bash
curl -X PUT http://localhost:8000/habits/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "done"}'
```

### Exemplo — sugestões de prioridade

```bash
curl http://localhost:8000/habits/suggestions
```

---

## Campos do hábito

| Campo | Tipo | Descrição |
|---|---|---|
| `name` | `string` | Nome do hábito (obrigatório) |
| `description` | `string` | Descrição opcional |
| `status` | `pending` / `done` | Estado do dia (default: `pending`) |
| `execution_time` | `HH:MM:SS` | Horário planejado de execução |
| `weekdays` | `[0..6]` | Dias da semana (0=segunda, 6=domingo) |

---

## Priorização por IA

O endpoint `GET /habits/suggestions` retorna os hábitos ordenados por prioridade. O modo ativo depende da presença de `ANTHROPIC_API_KEY`:

```
ANTHROPIC_API_KEY configurada?
    ├── Sim → chama Claude API (timeout 5s)
    │         ├── Sucesso → retorna ordem sugerida pela IA
    │         └── Falha / timeout → fallback para heurística local
    └── Não → heurística local (sem custo)
```

### Heurística local (sempre disponível, sem custo)

| Critério | Pontos |
|---|---|
| Status `pending` | +10 |
| Agendado para hoje (`weekdays`) | +5 |
| Horário de execução nos próximos 60 min | +8 |

### Claude API (quando `ANTHROPIC_API_KEY` configurada)

O seguinte contexto é enviado ao modelo `claude-haiku-4-5`:

```
Ordene os hábitos abaixo por prioridade de execução agora.
Retorne APENAS um array JSON com os IDs na ordem sugerida. Exemplo: [3,1,2]

- id=1 nome='Beber água' status=pending horario=08:00:00 dias=['MONDAY','WEDNESDAY']
- id=2 nome='Leitura'    status=done    horario=21:00:00 dias=['MONDAY','FRIDAY']
```

**Resposta sem `ANTHROPIC_API_KEY`** (heurística local):
```json
[
  { "id": 1, "name": "Beber água", "status": "pending", ... },
  { "id": 2, "name": "Leitura",    "status": "done",    ... }
]
```

**Resposta com `ANTHROPIC_API_KEY`** (ordem sugerida pela IA):
```json
[
  { "id": 2, "name": "Leitura",    "status": "done",    ... },
  { "id": 1, "name": "Beber água", "status": "pending", ... }
]
```

> Custo estimado por chamada ao `claude-haiku-4-5`: < $0.001 USD.
> Sem a chave configurada nenhuma chamada externa é feita.

---

## Arquitetura

```
Cliente HTTP
    │  JSON payload
    ▼
Camada API — FastAPI          app/api/habit_routes.py
    │  HabitCreate / HabitUpdate (Pydantic validado)
    ▼
Camada Service                app/services/habit_service.py
    ├── HabitService           orquestra regras de negócio
    └── PriorityAdvisor        pontua e ordena hábitos
    │  HabitOut list
    ▼
Camada Repository             app/repositories/habit_repository.py
    └── HabitRepository        leitura e escrita in-memory
```

Diagrama completo em `docs/arquitetura.mmd`.

---

## Estrutura de pastas

```
habit-tracker-api/
├── app/
│   ├── main.py                  # Entrypoint FastAPI
│   ├── exceptions.py            # Exceções de domínio
│   ├── api/
│   │   └── habit_routes.py      # Rotas /habits
│   ├── models/
│   │   └── habit.py             # Schemas Pydantic
│   ├── repositories/
│   │   └── habit_repository.py
│   └── services/
│       ├── habit_service.py
│       └── priority_advisor.py
├── tests/
│   ├── __init__.py
│   ├── test_habit_service.py
│   ├── test_habit_routes.py
│   ├── test_priority_advisor.py
│   └── test_integration.py
├── docs/
│   ├── escopo-mvp.md
│   ├── backlog.md
│   └── arquitetura.mmd
├── .env                         # Não versionado
├── .env.example                 # Template de variáveis
├── .gitignore
├── Makefile
└── requirements.txt
```

---

## Limitações do MVP

- Persistência **in-memory** — dados são perdidos ao reiniciar a aplicação
- **Sem autenticação** — todos os endpoints são públicos
- **Usuário único** — sem isolamento de dados por usuário
- Sem registro de conclusões por data (apenas status do dia atual)
- Sem métricas de streak ou taxa de conclusão

---

## Próximos passos

- [ ] Persistência com SQLAlchemy + SQLite (v0.2.0)
- [ ] Registro de conclusões por data com `POST /habits/{id}/completions`
- [ ] Autenticação via JWT (v0.3.0)
- [ ] Suporte a múltiplos usuários
- [ ] Relatórios semanais e streak (v0.4.0)
- [ ] PostgreSQL + Docker + CI/CD (v1.0.0)

---

## Convenções

- **Commits:** Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`, `test:`)
- **Branches:** `feature/nome`, `fix/nome`, `chore/nome`
- **Type hints:** obrigatórios em todas as funções
- **Erros de domínio:** centralizados em `app/exceptions.py`
- **Lógica de negócio:** isolada dos routers em `app/services/`
