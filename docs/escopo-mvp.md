# Escopo MVP — Habit Tracker API

**Versão:** 0.1.0
**Data:** 2026-05-03
**Contexto:** Uso pessoal — micro-API REST para controle de hábitos diários com priorização por IA.

---

## Objetivo

Prover uma API REST mínima e funcional que permita criar hábitos, registrar conclusões por data e consultar sugestões de priorização geradas por IA, com documentação interativa embutida.

---

## Requisitos Funcionais

### Hábitos

- `POST /habits` — criar um hábito com nome e descrição opcional
- `GET /habits` — listar todos os hábitos cadastrados
- `GET /habits/{id}` — obter detalhes de um hábito específico
- `DELETE /habits/{id}` — remover um hábito

### Conclusões

- `POST /habits/{id}/completions` — registrar conclusão de um hábito em uma data
- `GET /habits/{id}/completions` — listar conclusões de um hábito

### Priorização por IA

- `GET /habits/suggestions` — retornar sugestões de priorização geradas pela Anthropic Claude API com base no histórico de conclusões

### Saúde da API

- `GET /health` — verificar se a API está operacional

---

## Requisitos Não Funcionais

| Atributo | Decisão |
|---|---|
| Linguagem | Python 3.11 |
| Framework | FastAPI com Swagger UI embutido (`/docs`) |
| Validação | Pydantic v2 — schemas separados dos models ORM |
| Banco de dados | SQLite (arquivo local, zero configuração) |
| ORM | SQLAlchemy 2.x com sessão síncrona |
| IA | Anthropic Claude API via SDK oficial (`anthropic`) |
| Testes | Pytest + httpx — cobertura dos endpoints principais |
| Configuração | Variáveis de ambiente via `.env` + `python-dotenv` |
| Servidor | Uvicorn com `--reload` em desenvolvimento |
| Type hints | Obrigatórios em todas as funções |

---

## Fora de Escopo (v0.1.0)

- Autenticação e autorização (JWT, OAuth2)
- Suporte a múltiplos usuários
- Banco de dados PostgreSQL
- Docker / containerização
- CI/CD
- Rate limiting
- Exportação de dados (CSV, PDF)
- Métricas de streak e taxa de conclusão
- Interface web ou mobile
- Notificações (e-mail, push)
