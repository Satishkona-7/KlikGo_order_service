import httpx

from app.core.config import settings
from app.core.exceptions import (
    ProductInactiveException,
    ProductNotFoundException,
)


async def get_product(product_id: str) -> dict:
    url = f"{settings.PRODUCT_SERVICE_URL}/products/{product_id}"

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url)

    if response.status_code == 404:
        raise ProductNotFoundException()

    response.raise_for_status()

    product = response.json()

    if not product["is_active"]:
        raise ProductInactiveException()

    return product