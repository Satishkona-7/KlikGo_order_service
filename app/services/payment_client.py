import httpx

from app.core.config import settings


async def create_payment(
    order_id: str,
    payment_method: str,
    simulate_status: str,
) -> dict:
    url = f"{settings.PAYMENT_SERVICE_URL}/payments"

    payload = {
        "order_id": order_id,
        "payment_method": payment_method,
        "simulate_status": simulate_status,
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(
            url,
            json=payload,
        )

    response.raise_for_status()

    return response.json()