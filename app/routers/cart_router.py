from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.mongodb import get_database
from app.models.cart_model import (
    AddToCartRequest,
    UpdateCartItemRequest,
)
from app.services.cart_service import CartService
from app.utils.auth import get_current_user

router = APIRouter(
    prefix="/cart",
    tags=["Cart"],
)


def get_cart_service(
    db: AsyncIOMotorDatabase = Depends(get_database),
):
    return CartService(db)


@router.post(
    "/items",
    status_code=status.HTTP_201_CREATED,
)
async def add_to_cart(
    request: AddToCartRequest,
    current_user: dict = Depends(get_current_user),
    service: CartService = Depends(get_cart_service),
):
    return await service.add_to_cart(
        user_id=current_user["id"],
        product_id=request.product_id,
        quantity=request.quantity,
    )


@router.get("")
async def get_cart(
    current_user: dict = Depends(get_current_user),
    service: CartService = Depends(get_cart_service),
):
    return await service.get_cart(
        current_user["id"]
    )


@router.put("/items/{product_id}")
async def update_cart_item(
    product_id: str,
    request: UpdateCartItemRequest,
    current_user: dict = Depends(get_current_user),
    service: CartService = Depends(get_cart_service),
):
    return await service.update_quantity(
        user_id=current_user["id"],
        product_id=product_id,
        quantity=request.quantity,
    )


@router.delete("/items/{product_id}")
async def remove_cart_item(
    product_id: str,
    current_user: dict = Depends(get_current_user),
    service: CartService = Depends(get_cart_service),
):
    return await service.remove_item(
        user_id=current_user["id"],
        product_id=product_id,
    )


@router.delete("")
async def clear_cart(
    current_user: dict = Depends(get_current_user),
    service: CartService = Depends(get_cart_service),
):
    return await service.clear_cart(
        current_user["id"]
    )