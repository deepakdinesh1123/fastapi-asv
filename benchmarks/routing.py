"""Routing and request dispatch benchmarks."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from benchmarks.base import NoisyRunnerSuite


def _make_route_handler(route_index: int):
    def get_item(item_id: int, q: str | None = None, limit: int = 10) -> dict:
        return {
            "route": route_index,
            "item_id": item_id,
            "q": q,
            "limit": limit,
        }

    return get_item


class RoutingSuite(NoisyRunnerSuite):
    """Benchmark GET route dispatch with path and query parameters."""

    params = [10, 100, 500]
    param_names = ["route_count"]

    def setup(self, route_count: int) -> None:
        app = FastAPI()
        for idx in range(route_count):
            app.add_api_route(
                f"/v1/route-{idx}/items/{{item_id}}",
                _make_route_handler(idx),
                methods=["GET"],
            )

        self.client = TestClient(app)
        self.client.__enter__()
        self.first_url = "/v1/route-0/items/42?q=fastapi&limit=25"
        self.middle_url = f"/v1/route-{route_count // 2}/items/42?q=fastapi&limit=25"
        self.last_url = f"/v1/route-{route_count - 1}/items/42?q=fastapi&limit=25"

    def teardown(self, route_count: int) -> None:
        self.client.__exit__(None, None, None)

    def time_get_first_route(self, route_count: int) -> None:
        response = self.client.get(self.first_url)
        assert response.status_code == 200

    def time_get_middle_route(self, route_count: int) -> None:
        response = self.client.get(self.middle_url)
        assert response.status_code == 200

    def time_get_last_route(self, route_count: int) -> None:
        response = self.client.get(self.last_url)
        assert response.status_code == 200
