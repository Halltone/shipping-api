# Shipping API

API REST construida con **FastAPI**, **PostgreSQL** (`psycopg`) y **Arquitectura Hexagonal** para calcular y persistir envíos nacionales e internacionales.

## Arquitectura y Patrones de Diseño

- **Arquitectura Hexagonal:**
  - `domain/`: Entidad `Envio` (`domain/models.py`), puerto `RepositorioEnvios` con `ABC` (`domain/ports.py`), estrategias de tarifa y fábrica (`domain/strategies.py`). Sin dependencias de FastAPI ni de PostgreSQL.
  - `service/`: Caso de uso `ServicioEnvio` (`service/shipment_service.py`), encargado de validar reglas de entrada y orquestar el cálculo y la persistencia a través del puerto `RepositorioEnvios`.
  - `adapters/`: Adaptador HTTP en FastAPI (`adapters/api.py`), conexión Singleton a PostgreSQL (`adapters/database.py`) y repositorio PostgreSQL (`adapters/postgres_repository.py`).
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
- **Errores:** Devuelve `400 Bad Request` si `peso <= 0` o si `tipo_de_envio` no es válido.

### `GET /envios`

Lista todos los envíos registrados (`200 OK`).

## Pruebas Unitarias y Cobertura

Las pruebas usan un repositorio en memoria (`RepositorioEnMemoria`) y `app.dependency_overrides` para ejecutarse sin depender de una base de datos real:

```bash
pytest --cov=domain --cov=service --cov=adapters --cov-report=term-missing
```
