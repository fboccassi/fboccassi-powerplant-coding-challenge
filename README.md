# Powerplant production plan API

Implementación del challenge de producción de centrales eléctricas.

## Estado actual

El proyecto está en construcción: la ruta `/productionplan` y el planificador todavía no están implementados.

## Requisitos

- Python 3.10 o superior.
- La API debe escuchar en el puerto `8888`.
- El endpoint del challenge será `POST /productionplan`.

## Preparación local

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Arranque

```bash
uvicorn powerplant_api.main:app --reload --host 127.0.0.1 --port 8888
```

La documentación interactiva de FastAPI estará en <http://127.0.0.1:8888/docs>.

## Tests

Los tests se añadirán junto con la lógica. Cuando estén creados, se ejecutarán con:

```bash
pytest
```

La implementación y los tests se irán añadiendo por etapas. El cálculo de producción
se escribirá como lógica propia, sin utilizar un solver externo.
