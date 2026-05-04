# Backlog — Habit Tracker API

**Releases:** Core · Qualidade · Entrega Final

---

## Release 1 — Core

Entrega da estrutura base e funcionalidades essenciais de hábitos e conclusões.

---

### RF-01 — Criar hábito

- [ ] `POST /habits` retorna `201` com o hábito criado
- [ ] Payload exige `name` (string, não vazio); `description` é opcional
- [ ] Retorna `422` quando `name` está ausente ou vazio

### RF-02 — Listar hábitos

- [ ] `GET /habits` retorna `200` com array (vazio se não houver hábitos)
- [ ] Cada item contém `id`, `name`, `description`, `created_at`

### RF-03 — Detalhar hábito

- [ ] `GET /habits/{id}` retorna `200` com o hábito correspondente
- [ ] Retorna `404` quando o `id` não existe

### RF-04 — Remover hábito

- [ ] `DELETE /habits/{id}` retorna `204` sem corpo
- [ ] Retorna `404` quando o `id` não existe
- [ ] Conclusões associadas são removidas em cascata

### RF-05 — Registrar conclusão

- [ ] `POST /habits/{id}/completions` retorna `201` com a conclusão criada
- [ ] Payload exige `date` (formato `YYYY-MM-DD`)
- [ ] Retorna `404` quando o hábito não existe
- [ ] Retorna `409` quando já existe conclusão para o mesmo hábito na mesma data

### RF-06 — Listar conclusões

- [ ] `GET /habits/{id}/completions` retorna `200` com array de conclusões
- [ ] Cada item contém `id`, `habit_id`, `date`
- [ ] Retorna `404` quando o hábito não existe

---

### RT-01 — Configuração do banco de dados

- [ ] `app/database.py` configura SQLAlchemy com SQLite
- [ ] `DATABASE_URL` lida a partir de variável de ambiente
- [ ] Tabelas criadas automaticamente no startup via `Base.metadata.create_all`

### RT-02 — Models SQLAlchemy

- [ ] Model `Habit` com campos: `id`, `name`, `description`, `created_at`
- [ ] Model `Completion` com campos: `id`, `habit_id`, `date`
- [ ] Relacionamento `Habit` → `Completion` com `cascade="all, delete-orphan"`

### RT-03 — Schemas Pydantic

- [ ] Schemas separados dos models ORM (`HabitCreate`, `HabitResponse`, `CompletionCreate`, `CompletionResponse`)
- [ ] Todos os campos com type hints explícitos
- [ ] `model_config = ConfigDict(from_attributes=True)` nos schemas de resposta

### RT-04 — Roteamento

- [ ] Router `app/routers/habits.py` registrado em `app/main.py` com prefixo `/habits`
- [ ] Lógica de negócio isolada em `app/services/habit_service.py`

---

## Release 2 — Qualidade

Cobertura de testes e integração com IA.

---

### RF-07 — Sugestões de priorização por IA

- [ ] `GET /habits/suggestions` retorna `200` com lista de sugestões em texto
- [ ] Requisição enviada à Anthropic Claude API com histórico de conclusões dos últimos 7 dias
- [ ] Retorna `503` quando a Claude API está indisponível
- [ ] `ANTHROPIC_API_KEY` lida a partir de variável de ambiente; retorna `500` se ausente

### RF-08 — Health check

- [ ] `GET /health` retorna `200` com `{"status": "ok", "timestamp": "<UTC>"}`
- [ ] Responde em menos de 200 ms sem dependência de banco ou IA

---

### RT-05 — Testes de endpoints (CRUD)

- [ ] `tests/test_habits.py` cobre `POST`, `GET`, `DELETE` de hábitos
- [ ] `tests/test_completions.py` cobre `POST` e `GET` de conclusões
- [ ] Banco de dados de teste isolado (SQLite em memória)
- [ ] Todos os testes passam com `pytest -v`

### RT-06 — Testes de casos de erro

- [ ] Cobre `404` para hábito inexistente em todos os endpoints dependentes
- [ ] Cobre `422` para payload inválido em criação de hábito e conclusão
- [ ] Cobre `409` para conclusão duplicada

### RT-07 — Variáveis de ambiente

- [ ] `.env.example` documenta `DATABASE_URL` e `ANTHROPIC_API_KEY`
- [ ] `python-dotenv` carrega `.env` automaticamente no startup

---

## Release 3 — Entrega Final

Documentação, revisão e empacotamento para uso.

---

### RF-09 — Documentação interativa

- [ ] Swagger UI disponível em `GET /docs` com todos os endpoints descritos
- [ ] Cada endpoint tem `summary`, `tags` e `response_model` definidos
- [ ] Exemplos de request/response visíveis no Swagger

---

### RT-08 — Estrutura de pastas consolidada

- [ ] Estrutura final corresponde ao planejado: `app/routers/`, `app/models/`, `app/schemas/`, `app/services/`, `tests/`
- [ ] Nenhum import circular
- [ ] Arquivo `app/__init__.py` presente em todos os subpacotes

### RT-09 — Revisão de qualidade de código

- [ ] Type hints presentes em todas as funções
- [ ] Nenhum `print` ou código de debug no código de produção
- [ ] `requirements.txt` atualizado e pinado com todas as dependências utilizadas

### RT-10 — Commit final e tag de versão

- [ ] Todos os arquivos commitados seguindo Conventional Commits
- [ ] Tag `v0.1.0` criada no commit de entrega
