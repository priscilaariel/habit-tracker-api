# Roteiro de Demo Técnica — Habit Tracker API
**Duração:** 5 minutos | **Público:** Stakeholders técnicos

---

## [0:00 – 0:30] Contexto em uma frase

> "API REST em Python que registra hábitos diários e os prioriza automaticamente — com heurística local ou Claude API, com fallback automático."

Mostrar estrutura do projeto:

```bash
ls app/ tests/ docs/
```

---

## [0:30 – 1:00] Subir a API

```bash
make run
```

Apontar para o Swagger:

```
http://localhost:8000/docs
```

> "Documentação interativa gerada automaticamente pelo FastAPI."

---

## [1:00 – 2:00] Criar hábitos

```bash
curl -s -X POST http://localhost:8000/habits \
  -H "Content-Type: application/json" \
  -d '{"name": "Beber água", "execution_time": "08:00:00", "weekdays": [0,1,2,3,4,5,6]}' | python -m json.tool

curl -s -X POST http://localhost:8000/habits \
  -H "Content-Type: application/json" \
  -d '{"name": "Exercício", "execution_time": "07:00:00", "weekdays": [0,2,4]}' | python -m json.tool

curl -s -X POST http://localhost:8000/habits \
  -H "Content-Type: application/json" \
  -d '{"name": "Leitura", "execution_time": "21:00:00", "weekdays": [0,1,2,3,4,5,6]}' | python -m json.tool
```

> "Todos nascem com `status: pending`. Campos opcionais: horário e dias da semana."

---

## [2:00 – 2:30] Marcar hábito como concluído

```bash
curl -s -X PUT http://localhost:8000/habits/2 \
  -H "Content-Type: application/json" \
  -d '{"status": "done"}' | python -m json.tool
```

> "PATCH parcial — só atualiza o campo enviado."

---

## [2:30 – 3:30] Priorização por IA

```bash
curl -s http://localhost:8000/habits/suggestions | python -m json.tool
```

Mostrar que o hábito com `done` vai para o final. Explicar o fluxo:

```
ANTHROPIC_API_KEY presente?
  Sim → Claude API (timeout 5s) → falha? → heurística local
  Não → heurística local (pending +10 | agendado hoje +5 | dentro de 60min +8)
```

> "Roda sem custo nenhum. Com a chave, envia contexto ao Claude Haiku e usa a ordem que ele retorna."

---

## [3:30 – 4:00] Validação e erro

```bash
# Payload inválido
curl -s -X POST http://localhost:8000/habits \
  -H "Content-Type: application/json" \
  -d '{"name": ""}' | python -m json.tool

# ID inexistente
curl -s http://localhost:8000/habits/999 | python -m json.tool
```

> "422 para dado inválido, 404 para recurso inexistente — sem tratamento manual nas rotas."

---

## [4:00 – 4:30] Testes

```bash
make test
```

> "51 casos em 4 camadas: service, rotas, advisor e integração end-to-end. Repositório isolado por teste via `dependency_overrides`."

---

## [4:30 – 5:00] Arquitetura e próximos passos

```
Cliente → API (FastAPI) → Service → Repository (in-memory)
                       └→ PriorityAdvisor → Claude API (opcional)
```

**Próximos passos:**
- Persistência SQLAlchemy + SQLite
- Conclusões por data (`/habits/{id}/completions`)
- Autenticação JWT

---

## Perguntas esperadas

| Pergunta | Resposta curta |
|---|---|
| Por que in-memory? | MVP — zero dependência externa, foco na lógica |
| O que acontece sem a chave da IA? | Fallback automático para heurística local, sem erro |
| Como trocar o repositório por banco real? | Implementar a mesma interface em `HabitRepository`, injetar via `Depends` |
| Os testes chamam a API da Anthropic? | Não — `monkeypatch` intercepta antes da chamada HTTP |
