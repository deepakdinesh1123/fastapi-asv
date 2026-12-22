# fastapi-asv

[![PR Benchmarks](https://github.com/deepakdinesh1123/fastapi-asv/actions/workflows/benchmark-pr.yml/badge.svg)](https://github.com/deepakdinesh1123/fastapi-asv/actions/workflows/benchmark-pr.yml)
[![Nightly Benchmarks & Publish](https://github.com/deepakdinesh1123/fastapi-asv/actions/workflows/benchmark-publish.yml/badge.svg)](https://github.com/deepakdinesh1123/fastapi-asv/actions/workflows/benchmark-publish.yml)

Airspeed Velocity (`asv`) benchmark suite for [FastAPI](https://github.com/fastapi/fastapi), modeled after [`django/django-asv`](https://github.com/django/django-asv) and managed exclusively with [`uv`](https://docs.astral.sh/uv/).

**[Live Benchmark Dashboard →](https://deepakdinesh1123.github.io/fastapi-asv/)**

## Repository Structure

```text
fastapi-asv/
  pyproject.toml
  uv.lock
  asv.conf.json
  benchmarks/
    __init__.py
    base.py           # NoisyRunnerSuite shared variance controls
    routing.py        # GET dispatch with path & query params (10 / 100 / 500 routes)
    dependencies.py   # Nested sync, yield, and mixed Depends chains (depth 3 & 10)
    validation.py     # Pydantic v2 validation & JSONResponse vs. ORJSONResponse
    openapi.py        # OpenAPI schema generation time & peak memory (100 routes)
    imports.py        # Cold import latency & peak memory in a clean subprocess
  .github/
    workflows/
      benchmark-pr.yml       # PR base vs. head comparison into $GITHUB_STEP_SUMMARY
      benchmark-publish.yml  # Nightly `asv run NEW` + GitHub Pages publish
  README.md
```

## Running Locally

### 1. Install dependencies with `uv`

```bash
uv sync
```

`orjson` is declared as an optional dependency (and included in the default `dev` dependency group). To install with explicit extras:

```bash
uv sync --extra orjson
```

### 2. Verify benchmark discovery

```bash
uv run asv check
```

### 3. Record machine metadata (first run only)

```bash
uv run asv machine --yes
```

### 4. Run benchmarks

Run benchmarks against the latest commit on FastAPI's `main` branch:

```bash
uv run asv run
```

Run a quick smoke pass on the currently checked-out environment (without building historical commits):

```bash
uv run asv run --python=same --quick
```

Compare two commits or branches locally using interleaved rounds:

```bash
uv run asv continuous --interleave-rounds --rounds 2 --factor 1.08 <base_ref> <head_ref>
```

### 5. Build and preview the HTML dashboard

```bash
uv run asv publish
uv run asv preview
```

## Interpreting CI Numbers

> **Important:** Automated CI runs (`benchmark-pr.yml` and `benchmark-publish.yml`) execute on shared GitHub-hosted runners, where noisy-neighbor CPU contention, thermal throttling, and runner heterogeneity introduce variance.
>
> All benchmark classes inherit from `NoisyRunnerSuite` (`benchmarks/base.py`) and PR comparisons use `--interleave-rounds --rounds 2 --factor 1.08` to reduce noise, **but CI measurements should always be read as relative trends and regression deltas rather than absolute latency specifications.**

## CI Workflows

- **PR Benchmarks (`.github/workflows/benchmark-pr.yml`)**: Runs on `pull_request` and `workflow_dispatch`. Caches `.asv/env`, runs `asv continuous` comparing base vs. head on the same runner, and writes the comparison summary to `$GITHUB_STEP_SUMMARY`.
- **Nightly Benchmarks & Publish (`.github/workflows/benchmark-publish.yml`)**: Runs nightly on a cron schedule and via `workflow_dispatch`. Benchmarks new commits on FastAPI's `main` branch with `uv run asv run NEW`, commits only JSON results to a dedicated `results` branch (keeping `main` and PR diffs clean), and publishes `html/` to GitHub Pages.
