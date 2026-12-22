"""Dependency injection benchmarks for nested sync and yield Depends chains."""

from collections.abc import Generator

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from benchmarks.base import NoisyRunnerSuite


def _build_sync_chain(depth: int):
    def leaf() -> int:
        return 1

    current = leaf
    for _ in range(1, depth):
        prev = current

        def step(value: int = Depends(prev)) -> int:
            return value + 1

        current = step
    return current


def _build_yield_chain(depth: int):
    def leaf() -> Generator[int, None, None]:
        yield 1

    current = leaf
    for _ in range(1, depth):
        prev = current

        def step(value: int = Depends(prev)) -> Generator[int, None, None]:
            yield value + 1

        current = step
    return current


def _build_mixed_chain(depth: int):
    def leaf() -> Generator[int, None, None]:
        yield 1

    current = leaf
    for level in range(1, depth):
        prev = current
        if level % 2 == 0:

            def step(value: int = Depends(prev)) -> Generator[int, None, None]:
                yield value + 1

        else:

            def step(value: int = Depends(prev)) -> int:
                return value + 1

        current = step
    return current


class DependencySuite(NoisyRunnerSuite):
    """Benchmark nested FastAPI Depends resolution for sync and yield dependencies."""

    params = [3, 10]
    param_names = ["depth"]

    def setup(self, depth: int) -> None:
        app = FastAPI()

        sync_dep = _build_sync_chain(depth)
        yield_dep = _build_yield_chain(depth)
        mixed_dep = _build_mixed_chain(depth)

        @app.get("/sync")
        def sync_endpoint(total: int = Depends(sync_dep)) -> dict[str, int]:
            return {"depth": total}

        @app.get("/yield")
        def yield_endpoint(total: int = Depends(yield_dep)) -> dict[str, int]:
            return {"depth": total}

        @app.get("/mixed")
        def mixed_endpoint(total: int = Depends(mixed_dep)) -> dict[str, int]:
            return {"depth": total}

        self.client = TestClient(app)
        self.client.__enter__()

    def teardown(self, depth: int) -> None:
        self.client.__exit__(None, None, None)

    def time_sync_depends(self, depth: int) -> None:
        response = self.client.get("/sync")
        assert response.status_code == 200

    def time_yield_depends(self, depth: int) -> None:
        response = self.client.get("/yield")
        assert response.status_code == 200

    def time_mixed_depends(self, depth: int) -> None:
        response = self.client.get("/mixed")
        assert response.status_code == 200
