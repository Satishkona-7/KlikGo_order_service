from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict

from app.core.constants import OrderStatus, PaymentStatus


class OrderItem(BaseModel):
    product_id: str
    product_name: str
    product_image: str
    price: float
    quantity: int
    total: float


class ShippingAddress(BaseModel):
    full_name: str
    mobile_number: str
    address_line_1: str
    address_line_2: str | None = None
    city: str
    state: str
    postal_code: str
    country: str


class CheckoutPaymentRequest(BaseModel):
    payment_method: str
    simulate_status: PaymentStatus = PaymentStatus.SUCCESS


class PlaceOrderRequest(BaseModel):
    shipping_address: ShippingAddress
    payment: CheckoutPaymentRequest


class UpdateOrderPaymentRequest(BaseModel):
    payment_status: PaymentStatus
    status: OrderStatus


class Order(BaseModel):
    order_id: str | None = None
    order_number: str
    user_id: str
    items: List[OrderItem]

    subtotal: float
    tax: float
    shipping_charge: float
    discount: float
    grand_total: float

    status: OrderStatus = OrderStatus.PENDING
    payment_status: PaymentStatus = PaymentStatus.PENDING

    shipping_address: ShippingAddress

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )


class OrderResponse(BaseModel):
    order_id: str
    order_number: str
    user_id: str
    items: List[OrderItem]

    subtotal: float
    tax: float
    shipping_charge: float
    discount: float
    grand_total: float

    status: OrderStatus
    payment_status: PaymentStatus

    shipping_address: ShippingAddress

    created_at: datetime
    updated_at: datetime