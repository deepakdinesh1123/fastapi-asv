"""OpenAPI schema generation benchmarks for a 100-route FastAPI application."""

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

from benchmarks.base import NoisyRunnerSuite


class ItemInput(BaseModel):
    name: str
    description: str | None = None
    price: float = Field(gt=0)
    tags: list[str] = Field(default_factory=list)


class ItemOutput(ItemInput):
    id: int
    active: bool = True


def _build_100_route_app() -> FastAPI:
    app = FastAPI(title="FastAPI ASV OpenAPI Benchmark", version="1.0.0")

    for idx in range(100):
        if idx % 2 == 0:

            def get_endpoint(
                item_id: int,
                q: str | None = Query(default=None, max_length=64),
                limit: int = Query(default=20, ge=1, le=100),
            ) -> ItemOutput:
                return ItemOutput(id=item_id, name=q or "item", price=float(limit))

            app.add_api_route(
                f"/api/v1/resource-{idx}/{{item_id}}",
                get_endpoint,
                methods=["GET"],
                response_model=ItemOutput,
                tags=[f"group-{idx // 10}"],
                name=f"get_resource_{idx}",
            )
        else:

            def post_endpoint(
                item_id: int,
                payload: ItemInput,
            ) -> ItemOutput:
                return ItemOutput(id=item_id, **payload.model_dump())

            app.add_api_route(
                f"/api/v1/resource-{idx}/{{item_id}}",
                post_endpoint,
                methods=["POST"],
                response_model=ItemOutput,
                tags=[f"group-{idx // 10}"],
                name=f"create_resource_{idx}",
            )

    return app


class OpenAPISuite(NoisyRunnerSuite):
    """Benchmark OpenAPI schema generation time and peak memory on 100 routes."""

    def setup(self) -> None:
        self.app = _build_100_route_app()

    def time_openapi_schema(self) -> None:
        self.app.openapi_schema = None
        schema = self.app.openapi()
        assert len(schema["paths"]) == 100

    def peakmem_openapi_schema(self) -> None:
        self.app.openapi_schema = None
        schema = self.app.openapi()
        assert len(schema["paths"]) == 100
