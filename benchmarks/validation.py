"""Pydantic v2 request validation and JSON vs. ORJSON response serialization benchmarks."""

import json

from fastapi import FastAPI
from fastapi.responses import JSONResponse, ORJSONResponse
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

from benchmarks.base import NoisyRunnerSuite

try:
    import orjson  # noqa: F401

    HAS_ORJSON = True
except ImportError:
    HAS_ORJSON = False


class Address(BaseModel):
    street: str
    city: str
    state: str
    postal_code: str
    country: str = "US"


class LineItem(BaseModel):
    sku: str
    name: str
    quantity: int = Field(ge=1)
    unit_price: float = Field(ge=0.0)
    tags: list[str] = Field(default_factory=list)


class OrderPayload(BaseModel):
    order_id: int
    customer_name: str
    customer_email: str
    priority: int = Field(ge=1, le=5)
    shipping_address: Address
    billing_address: Address
    items: list[LineItem]
    metadata: dict[str, str] = Field(default_factory=dict)


def _sample_order_dict() -> dict:
    return {
        "order_id": 987654,
        "customer_name": "Ada Lovelace",
        "customer_email": "ada@example.com",
        "priority": 2,
        "shipping_address": {
            "street": "123 Analytical Engine Way",
            "city": "London",
            "state": "LN",
            "postal_code": "SW1A 1AA",
            "country": "GB",
        },
        "billing_address": {
            "street": "456 Difference Engine Rd",
            "city": "London",
            "state": "LN",
            "postal_code": "SW1A 2AA",
            "country": "GB",
        },
        "items": [
            {
                "sku": f"SKU-{i:04d}",
                "name": f"Benchmark Component {i}",
                "quantity": (i % 5) + 1,
                "unit_price": round(9.99 + i * 1.25, 2),
                "tags": ["hardware", f"batch-{i % 4}", "featured"],
            }
            for i in range(25)
        ],
        "metadata": {
            "source": "web",
            "campaign": "asv-benchmark",
            "region": "eu-west",
            "trace_id": "0123456789abcdef",
        },
    }


class ValidationSuite(NoisyRunnerSuite):
    """Benchmark Pydantic v2 validation and JSONResponse vs. ORJSONResponse serialization."""

    def setup(self) -> None:
        payload_dict = _sample_order_dict()
        self.payload_bytes = json.dumps(payload_dict).encode("utf-8")
        self.headers = {"content-type": "application/json"}
        preloaded_order = OrderPayload.model_validate(payload_dict)

        app = FastAPI()

        @app.post(
            "/orders/json",
            response_model=OrderPayload,
            response_class=JSONResponse,
        )
        def create_order_json(order: OrderPayload) -> OrderPayload:
            return order

        @app.get(
            "/orders/serialize-json",
            response_model=OrderPayload,
            response_class=JSONResponse,
        )
        def serialize_order_json() -> OrderPayload:
            return preloaded_order

        if HAS_ORJSON:

            @app.post(
                "/orders/orjson",
                response_model=OrderPayload,
                response_class=ORJSONResponse,
            )
            def create_order_orjson(order: OrderPayload) -> OrderPayload:
                return order

            @app.get(
                "/orders/serialize-orjson",
                response_model=OrderPayload,
                response_class=ORJSONResponse,
            )
            def serialize_order_orjson() -> OrderPayload:
                return preloaded_order

        self.client = TestClient(app)
        self.client.__enter__()

    def teardown(self) -> None:
        self.client.__exit__(None, None, None)

    def time_validate_and_json_response(self) -> None:
        response = self.client.post(
            "/orders/json",
            content=self.payload_bytes,
            headers=self.headers,
        )
        assert response.status_code == 200

    def time_validate_and_orjson_response(self) -> None:
        if not HAS_ORJSON:
            raise NotImplementedError("orjson optional dependency is not installed")
        response = self.client.post(
            "/orders/orjson",
            content=self.payload_bytes,
            headers=self.headers,
        )
        assert response.status_code == 200

    def time_serialize_json_response(self) -> None:
        response = self.client.get("/orders/serialize-json")
        assert response.status_code == 200

    def time_serialize_orjson_response(self) -> None:
        if not HAS_ORJSON:
            raise NotImplementedError("orjson optional dependency is not installed")
        response = self.client.get("/orders/serialize-orjson")
        assert response.status_code == 200
