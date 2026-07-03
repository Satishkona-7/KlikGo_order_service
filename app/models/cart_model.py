from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict, Field


class CartItem(BaseModel):
    product_id: str
    product_name: str
    product_image: str
    price: float = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    total: float


class AddToCartRequest(BaseModel):
    product_id: str
    quantity: int = Field(..., gt=0)


class UpdateCartItemRequest(BaseModel):
    quantity: int = Field(..., gt=0)


class Cart(BaseModel):
    id: str | None = None
    user_id: str
    items: List[CartItem] = []
    subtotal: float = 0.0
    tax: float = 0.0
    shipping_charge: float = 0.0
    discount: float = 0.0
    grand_total: float = 0.0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True
    )


class CartResponse(BaseModel):
    user_id: str
    items: List[CartItem]
    subtotal: float
    tax: float
    shipping_charge: float
    discount: float
    grand_total: float