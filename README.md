# fastapi-asv

[![PR Benchmarks](https://github.com/deepakdinesh1123/fastapi-asv/actions/workflows/benchmark-pr.yml/badge.svg)](https://github.com/deepakdinesh1123/fastapi-asv/actions/workflows/benchmark-pr.yml)
[![Nightly Benchmarks & Publish](https://github.com/deepakdinesh1123/fastapi-asv/actions/workflows/benchmark-publish.yml/badge.svg)](https://github.com/deepakdinesh1123/fastapi-asv/actions/workflows/benchmark-publish.yml)

Continuous benchmarks for [FastAPI](https://github.com/fastapi/fastapi) using [Airspeed Velocity (asv)](https://asv.readthedocs.io/) and [uv](https://docs.astral.sh/uv/), modeled after [django/django-asv](https://github.com/django/django-asv).

- Dashboard: https://deepakdinesh1123.github.io/fastapi-asv/
- Regressions feed: https://deepakdinesh1123.github.io/fastapi-asv/regressions.xml

## Suites

- `benchmarks/routing.py`: GET dispatch with path and query params across 10, 100, and 500 routes.
- `benchmarks/dependencies.py`: Nested `Depends` chains (depth 3 and 10) for sync, yield, and mixed dependencies.
- `benchmarks/validation.py`: Pydantic v2 nested model validation and `JSONResponse` vs `ORJSONResponse` serialization.
- `benchmarks/openapi.py`: `app.openapi()` generation time and peak memory on a 100-route app.
- `benchmarks/imports.py`: Cold `import fastapi` latency and peak memory in a clean subprocess.

## Running locally

```bash
uv sync
uv run asv check
uv run asv machine --yes
uv run asv run
```

Compare two refs locally:

```bash
uv run asv continuous --interleave-rounds --rounds 2 --factor 1.08 <base_ref> <head_ref>
```

Build and preview the HTML dashboard:

```bash
uv run asv publish
uv run asv preview
```

## Note on CI results

Nightly and PR runs execute on shared GitHub-hosted runners (`ubuntu-latest`). Treat CI numbers as relative trends and regression deltas rather than absolute latency specs. Raw JSON results are stored on the `results` branch so `main` stays clean.
