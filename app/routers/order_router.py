from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.mongodb import get_database
from app.models.order_model import (
    OrderResponse,
    PlaceOrderRequest,
    UpdateOrderPaymentRequest,
)
from app.services.order_service import OrderService
from app.utils.auth import get_current_user

router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)


def get_order_service(
    db: AsyncIOMotorDatabase = Depends(get_database),
):
    return OrderService(db)


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
async def place_order(
    request: PlaceOrderRequest,
    current_user: dict = Depends(get_current_user),
    service: OrderService = Depends(get_order_service),
):
    return await service.place_order(
        user_id=current_user["id"],
        shipping_address=request.shipping_address.model_dump(),
        payment=request.payment.model_dump(),
    )


@router.get(
    "",
    response_model=list[OrderResponse],
)
async def get_orders(
    current_user: dict = Depends(get_current_user),
    service: OrderService = Depends(get_order_service),
):
    return await service.get_orders(
        current_user["id"]
    )


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
)
async def get_order(
    order_id: str,
    service: OrderService = Depends(get_order_service),
):
    return await service.get_order(order_id)


@router.patch(
    "/{order_id}/cancel",
    response_model=OrderResponse,
)
async def cancel_order(
    order_id: str,
    service: OrderService = Depends(get_order_service),
):
    return await service.cancel_order(order_id)


@router.patch(
    "/{order_id}/payment",
    response_model=OrderResponse,
)
async def update_order_payment(
    order_id: str,
    request: UpdateOrderPaymentRequest,
    service: OrderService = Depends(get_order_service),
):
    return await service.update_order_payment(
        order_id=order_id,
        payment_status=request.payment_status,
        status=request.status,
    )