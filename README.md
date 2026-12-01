# Powerplant Production Plan

A small FastAPI service for the powerplant coding challenge. It accepts a load, fuel prices and a list of plants, then returns a production plan.

Challenge description: [GEM SPaaS Powerplant Coding Challenge](https://github.com/gem-spaas/powerplant-coding-challenge).

## Run locally

Requires Python 3.11 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn powerplant_api.main:app --reload --host 127.0.0.1 --port 8888
```

The API listens on port `8888`. Interactive docs are at <http://127.0.0.1:8888/docs>.

## API

`POST /productionplan` accepts the JSON structure used in the challenge examples. A successful response is a list of plants and their assigned output:

```json
[
  {"name": "windpark1", "p": 90.0},
  {"name": "gasfiredbig1", "p": 460.0}
]
```

The planner checks plant on/off combinations and allocates output in 0.1 MW steps. It uses fuel cost divided by efficiency; gas also includes the optional CO2 cost from the challenge. Wind availability scales a wind plant's `pmax`. `pmin` is left unchanged because the challenge does not specify how wind availability affects it.

With the API running locally, send the official third example with:

```bash
curl -X POST http://127.0.0.1:8888/productionplan \
  -H "Content-Type: application/json" \
  --data-binary @tests/fixtures/payload3.json
```

The result should match [`response3.json`](tests/fixtures/response3.json).

Invalid requests and loads that cannot be met return `422`. Unexpected errors are logged and return `500`.

The exhaustive search is intended for the small plant lists in this challenge; its number of combinations grows exponentially with the number of plants.

## Run with Docker

```bash
docker build -t powerplant-api .
docker run --rm --name powerplant-api -p 8888:8888 powerplant-api
```

Open <http://127.0.0.1:8888/docs> while the container is running.

## Checks

```bash
pytest -q
ruff check .
```

The official example payloads are kept in [`tests/fixtures/`](tests/fixtures/): [`payload1.json`](tests/fixtures/payload1.json), [`payload2.json`](tests/fixtures/payload2.json) and [`payload3.json`](tests/fixtures/payload3.json). [`response3.json`](tests/fixtures/response3.json) is the expected response for `payload3.json`.

GitHub Actions runs the tests and Ruff on pushes and pull requests to `develop` and `main`. It also builds the Docker image and checks that the API responds on port `8888`.
