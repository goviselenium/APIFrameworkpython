# Templates

Golden boilerplate for extending the framework. Copy one of these when adding a new building block.

## 1. New endpoints (`src/constants/endpoints.py`)

```python
class Endpoints:
    PRODUCTS = "/api/v1/products"
    PRODUCT = "/api/v1/products/{product_id}"
```

## 2. New schema (`src/schemas/product_schema.py`)

```python
from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., ge=0)


class Product(BaseModel):
    model_config = ConfigDict(extra="forbid")   # contract-strict response

    id: int
    name: str
    price: float
```

## 3. New factory (`src/factories/product_factory.py`)

```python
import uuid
from faker import Faker
from src.schemas.product_schema import ProductCreate

fake = Faker()


class ProductFactory:
    @staticmethod
    def create_payload(**overrides: object) -> ProductCreate:
        payload = ProductCreate(name=fake.commerce_product(), price=round(fake.pyfloat(min_value=1, max_value=99, right_digits=2), 2))
        return payload.model_copy(update=overrides)  # type: ignore[return-value]
```

## 4. New service client (`src/clients/products_client.py`)

```python
from src.clients.base_client import ApiResponse, BaseApiClient
from src.constants.endpoints import Endpoints
from src.schemas.product_schema import ProductCreate


class ProductsClient(BaseApiClient):
    def set_token(self, token_header: dict[str, str]) -> "ProductsClient":
        self.default_headers.update(token_header)
        return self

    def create_product(self, payload: ProductCreate | dict) -> ApiResponse:
        body = payload.model_dump(exclude_none=True) if isinstance(payload, ProductCreate) else payload
        return self.post(Endpoints.PRODUCTS, payload=body)

    def get_product(self, product_id: str | int) -> ApiResponse:
        return self.get(Endpoints.PRODUCT.format(product_id=product_id))
```

## 5. New fixture (`src/fixtures/api_clients.py`)

```python
@pytest.fixture()
def products_client(
    settings: Settings, api_request_context: Any, auth_headers: dict[str, str]
) -> ProductsClient:
    return ProductsClient(api_request_context, settings).set_token(auth_headers)
```

(Then re-export it in `tests/conftest.py`.)

## 6. New test file (`tests/regression/test_products_crud.py`)

```python
import pytest

from src.clients.products_client import ProductsClient
from src.factories.product_factory import ProductFactory
from src.schemas.product_schema import Product
from src.utils.assertions import assert_status

pytestmark = [pytest.mark.regression]


def test_create_product_returns_valid_schema(products_client: ProductsClient):
    response = products_client.create_product(ProductFactory.create_payload())
    assert_status(response, 201)
    Product.model_validate(response.json())   # strict contract validation
```

## 7. Mock-backed component test (`tests/component/`)

```python
def test_products_component(mock_api):
    products = mock_api(ProductsClient)     # client bound to the in-process mock
    response = products.get("/health")
    assert_status(response, 200)
```
