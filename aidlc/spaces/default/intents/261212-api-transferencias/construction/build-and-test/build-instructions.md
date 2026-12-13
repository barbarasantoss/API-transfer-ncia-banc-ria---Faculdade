# Build Instructions — API de Transferência entre Contas Bancárias

> Upstream: [`code-generation-plan`](../code-generation/code-generation-plan.md) | [`unit-test-instructions`](../code-generation/unit-test-instructions.md) | [`code-summary`](../code-generation/code-summary.md)

## Pré-requisitos

- Python 3.11+ (testado com Python 3.12.10)
- pip

## Instalação de dependências

```bash
pip install -r requirements.txt
```

Dependências: `fastapi`, `uvicorn[standard]`, `sqlalchemy`, `pytest`, `httpx`, `anyio[trio]`, `pytest-asyncio`.

## Variáveis de ambiente

Nenhuma variável de ambiente obrigatória. O banco SQLite é criado automaticamente em `transferencias.db` na raiz do projeto ao iniciar a aplicação.

## Build (verificação)

Este projeto Python não requer compilação. Verificação de imports e sintaxe:

```bash
python -c "from app.main import app; print('OK')"
```

## Execução da API

```bash
uvicorn app.main:app --reload
```

A API estará disponível em `http://127.0.0.1:8000`. Documentação interativa em `http://127.0.0.1:8000/docs`.

## Execução dos testes

```bash
python -m pytest tests/ -v
```

**Comando exato, a partir da raiz do workspace.**

## Troubleshooting

| Problema | Solução |
|---|---|
| `ModuleNotFoundError: No module named 'app'` | Execute `python -m pytest` a partir da raiz do workspace, não de dentro de `tests/` |
| `pytest` não encontrado | Use `python -m pytest` em vez de `pytest` diretamente |
| `OperationalError: database is locked` | Execute com um único worker; SQLite não suporta múltiplos writers concorrentes em produção |
| Warnings sobre `datetime.utcnow()` | Internos ao SQLAlchemy; não afetam funcionamento |
| Warnings sobre `httpx` com `starlette.testclient` | Internos ao Starlette; não afetam os testes |
