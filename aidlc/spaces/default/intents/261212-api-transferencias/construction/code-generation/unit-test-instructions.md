# Unit Test Instructions — API de Transferência entre Contas Bancárias

## Framework

**Pytest** com `httpx` para testes de API.

## Pré-requisitos

```bash
pip install -r requirements.txt
```

Dependências de teste: `pytest`, `httpx`, `pytest-asyncio` (já incluídas em `requirements.txt`).

## Comando exato para executar os testes

```bash
pytest tests/ -v
```

Execute a partir da raiz do workspace (`c:\Users\barba\api-transferencias-v2`).

Para executar um arquivo específico:

```bash
pytest tests/test_models.py -v
pytest tests/test_crud.py -v
pytest tests/test_schemas.py -v
pytest tests/test_api.py -v
```

## Estratégia de testes

**Metodologia:** test-after (implementar → testar)
**Estratégia:** Minimal — 1 teste por requisito + happy-path por componente
**Total esperado:** ~10 testes

## Isolamento do banco de dados

Os testes usam SQLite em memória (`:memory:`) via fixture de session-scoped, garantindo isolamento completo entre testes e sem dependência de arquivo `transferencias.db`.

## Cobertura esperada

- Mínimo: happy-path de cada endpoint + casos de erro principais
- Sem floor de cobertura numérica definida para este escopo (`express` não impõe floor)
- Build and Test verificará a suite completa

## Arquivos de teste

| Arquivo | Foco |
|---|---|
| `tests/test_models.py` | Criação de modelos, restrição de unicidade |
| `tests/test_crud.py` | Lógica de transferência, idempotência, validações |
| `tests/test_schemas.py` | Validação de schemas Pydantic |
| `tests/test_api.py` | Endpoints HTTP via TestClient |

## Mocking / Stubbing

Sem mocks externos necessários. Banco de dados em memória substitui o SQLite de arquivo para todos os testes.
