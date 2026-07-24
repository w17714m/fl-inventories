# proyecto-uv-flask

Inventory API Demo en **Flask** con **uv**, orientada a buenas prácticas
(capas SOLID, schemas Pydantic, SQLAlchemy, CORS, tests y cobertura 100%).

Incluye:

- API REST de inventario (`/api/inventory`)
- Subida de imágenes (`/api/uploads`)
- WebSocket de eventos (`/ws/inventory`)
- UI HTML encadenada a todas las operaciones
- Validación Pydantic de body/query/form
- Tests con pytest + cobertura mínima del 100%
- Lint con Ruff (incl. pydocstyle Google) y documentación con Sphinx

## Requisitos

- Python `>= 3.12`
- [uv](https://github.com/astral-sh/uv)

## Instalación

```bash
uv sync --group dev
```

## Comandos

Todos los tasks se ejecutan con `uv run task <nombre>`:

| Comando | Descripción |
|---|---|
| `uv run task run` | Arranca la API en modo desarrollo (Flask) |
| `uv run task test` | Ejecuta la suite de tests |
| `uv run task cov` | Tests + reporte de cobertura (mínimo 100%) |
| `uv run task ruff` | Lint con Ruff |
| `uv run task ruff-fix` | Lint y aplica correcciones automáticas |
| `uv run task docs` | Genera la documentación Sphinx en HTML |

### Equivalentes directos

```bash
uv run flask --app runner:app run --debug --port 5000
uv run pytest
uv run pytest --cov=src --cov-report=term-missing --cov-report=html --cov-fail-under=100
uv run ruff check src tests
uv run ruff check --fix src tests
uv run sphinx-build -b html docs/source docs/build/html
```

## Uso rápido

1. Instalar dependencias:

```bash
uv sync --group dev
```

2. Levantar el servidor:

```bash
uv run task run
```

3. Abrir:

- API / UI: `http://127.0.0.1:5000`
- Health: `http://127.0.0.1:5000/health`

API key por defecto (header `X-API-Key`): `demo-secret`

## Auth y CORS

- Header: `X-API-Key: demo-secret`
- Cookie opcional: `session_id` (expuesta en `X-Session-Seen` al crear)
- CORS configurable vía `CORS_ORIGINS` en `.env` (ver `.env.example`)

## UI

- `/` listado + filtros + export + refresh API
- `/ui/products/new` crear (form HTML + JSON API)
- `/ui/products/<id>` detalle + adjust stock + delete
- `/ui/products/<id>/edit` PUT / PATCH
- `/ui/upload` upload (soporta `?sku=`)
- `/ui/ws` websocket (ping + `stock_changed`)

## Arquitectura SOLID

| Principio | Aplicación |
|-----------|------------|
| SRP | blueprints HTTP, services dominio, repositories persistencia |
| OCP | jerarquía `AppError`; nuevos endpoints sin tocar services |
| LSP | `ProductRepository` Protocol + `SqlAlchemyProductRepository` |
| ISP | contratos de repo/service acotados |
| DIP | `InventoryService` depende de `ProductRepository` |

## Documentación Sphinx

```bash
uv run task docs
```

## Curl

```bash
curl "http://127.0.0.1:5000/api/inventory/products"
curl -X POST "http://127.0.0.1:5000/api/inventory/products" -H "X-API-Key: demo-secret" -H "Content-Type: application/json" -d "{\"sku\":\"SKU-100\",\"name\":\"Cable USB\",\"quantity\":5,\"unit_price\":9.9,\"category\":\"cables\",\"is_active\":true}"
```
