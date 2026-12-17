# Shipping API

API REST construida con **FastAPI**, **PostgreSQL** (`psycopg`) y **Arquitectura Hexagonal** para calcular y persistir envíos nacionales e internacionales.

## Arquitectura y Patrones de Diseño

- **Arquitectura Hexagonal:**
  - `domain/`: Entidad `Envio` y validaciones de invariantes (`peso` finito `> 0` y `<= 1000.0` kg al crear, permitiendo reconstruir históricos mediante `Envio.reconstruir`; `tipo_de_envio` normalizado; `costo_total` en `Decimal` con `ROUND_HALF_UP` y `> 0.00`) en `domain/models.py`; estrategias de tarifa y fábrica (`domain/strategies.py`). Sin dependencias de FastAPI ni de PostgreSQL.
  - `application/`: Puertos de entrada (`application/ports/inbound.py`) y salida (`application/ports/outbound.py`), y caso de uso `ServicioEnvio` (`application/services/shipment_service.py`).
  - `adapters/`:
    - `adapters/inbound/http/`: Adaptador HTTP en FastAPI (`api.py`), desacoplado de la composición y de la persistencia.
    - `adapters/outbound/postgres/`: Conexión Singleton a PostgreSQL (`database.py`) y repositorio PostgreSQL (`postgres_repository.py`) con `NUMERIC(12, 2)` y migración segura.
  - `composition.py` y `main.py`: *Composition root* y arranque de la aplicación (`lifespan` inicializa el esquema una sola vez).
- **Patrones implementados:**
  - **Singleton:** `DatabaseConnection` garantiza una única instancia y lee `DATABASE_URL` desde variables de entorno.
  - **Strategy:** `EstrategiaEnvio` (`EnvioNacional`: `peso * 2`, `EnvioInternacional`: `peso * 10`).
  - **Factory:** `EnvioFactory.crear(tipo_de_envio)` instancia la estrategia correspondiente y lanza `ValueError` si el tipo no es válido.

## Requisitos

- Docker y Docker Compose (para ejecución en contenedores), o
- Python 3.12+ y una instancia de PostgreSQL (para ejecución local).

## Ejecución con Docker

Levanta la base de datos PostgreSQL y la API juntas:

```bash
docker compose up --build
```

Una vez iniciados los servicios:
- API disponible en: `http://localhost:8000`
- Documentación interactiva (Swagger UI): `http://localhost:8000/docs`

Para detener los contenedores:

```bash
docker compose down
```

## Instalación y Ejecución Local

1. Crear y activar un entorno virtual:

```bash
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
```

2. Instalar dependencias:

```bash
pip install -r requirements.txt
```

3. Configurar la variable de entorno `DATABASE_URL` (por defecto usa `postgresql://postgres:postgres@localhost:5432/shipping_db`):

```bash
# Linux / macOS:
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/shipping_db"
# Windows (PowerShell):
$env:DATABASE_URL="postgresql://postgres:postgres@localhost:5432/shipping_db"
```

4. Iniciar el servidor:

```bash
uvicorn main:app --reload
```

## Endpoints

### `POST /envios`

Calcula el costo del envío y lo guarda en base de datos.

- **Body:**
  ```json
  {
    "peso": 5.0,
    "tipo_de_envio": "nacional"
  }
  ```
- **Tipos válidos:** `"nacional"` (`peso * 2`), `"internacional"` (`peso * 10`).
- **Respuesta `201 Created`:**
  ```json
  {
    "id": 1,
    "peso": 5.0,
    "tipo_de_envio": "nacional",
    "costo_total": 10.0
  }
  ```
- **Errores:** Devuelve `400 Bad Request` si `peso <= 0`, no es finito, supera `1000.0` kg, si el costo redondeado es `0.00` o si `tipo_de_envio` no es válido.

### `GET /envios`

Lista todos los envíos registrados (`200 OK`).

## Pruebas Unitarias y Cobertura

Las pruebas usan un repositorio en memoria (`RepositorioEnMemoria`) y `app.dependency_overrides` para ejecutarse sin depender de una base de datos real:

```bash
# Pruebas unitarias
pytest --cov=domain --cov=application --cov=adapters --cov-report=term-missing

# Pruebas unitarias + integración con PostgreSQL (PowerShell)
$env:RUN_POSTGRES_TESTS="1"
pytest --cov=domain --cov=application --cov=adapters --cov-report=term-missing
```
