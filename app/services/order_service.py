from datetime import datetime, timezone

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.constants import (
    OrderStatus,
    PaymentStatus,
)
from app.core.exceptions import (
    EmptyCartException,
    OrderNotFoundException,
)
from app.services.payment_client import create_payment
from app.utils.helpers import (
    generate_order_number,
    serialize_document,
    serialize_documents,
)


class OrderService:

    def __init__(
        self,
        db: AsyncIOMotorDatabase,
    ):
        self.cart_collection = db["carts"]
        self.order_collection = db["orders"]

    async def place_order(
        self,
        user_id: str,
        shipping_address: dict,
        payment: dict,
    ):
        cart = await self.cart_collection.find_one(
            {
                "user_id": user_id
            }
        )

        if not cart or not cart["items"]:
            raise EmptyCartException()

        now = datetime.now(timezone.utc)

        order = {
            "order_number": generate_order_number(),
            "user_id": user_id,
            "items": cart["items"],
            "subtotal": cart["subtotal"],
            "discount": cart["discount"],
            "tax": cart["tax"],
            "shipping_charge": cart["shipping_charge"],
            "grand_total": cart["grand_total"],
            "status": OrderStatus.PENDING,
            "payment_status": PaymentStatus.PENDING,
            "shipping_address": shipping_address,
            "created_at": now,
            "updated_at": now,
        }

        result = await self.order_collection.insert_one(
            order
        )

        order_id = str(result.inserted_id)

        try:
            await create_payment(
                order_id=order_id,
                payment_method=payment["payment_method"],
                simulate_status=payment["simulate_status"],
            )
        except Exception:
            await self.order_collection.delete_one(
                {
                    "_id": result.inserted_id
                }
            )
            raise

        await self.cart_collection.delete_one(
            {
                "_id": cart["_id"]
            }
        )

        updated_order = await self.order_collection.find_one(
            {
                "_id": result.inserted_id
            }
        )

        return serialize_document(
            updated_order,
            "order_id",
        )

    async def get_orders(
        self,
        user_id: str,
    ):
        orders = await self.order_collection.find(
            {
                "user_id": user_id
            }
        ).to_list(None)

        return serialize_documents(
            orders,
            "order_id",
        )

    async def get_order(
        self,
        order_id: str,
    ):
        order = await self.order_collection.find_one(
            {
                "_id": ObjectId(order_id)
            }
        )

        if not order:
            raise OrderNotFoundException()

        return serialize_document(
            order,
            "order_id",
        )

    async def cancel_order(
        self,
        order_id: str,
    ):
        result = await self.order_collection.update_one(
            {
                "_id": ObjectId(order_id)
            },
            {
                "$set": {
                    "status": OrderStatus.CANCELLED,
                    "updated_at": datetime.now(
                        timezone.utc
                    ),
                }
            },
        )

        if result.matched_count == 0:
            raise OrderNotFoundException()

        order = await self.order_collection.find_one(
            {
                "_id": ObjectId(order_id)
            }
        )

        return serialize_document(
            order,
            "order_id",
        )

    async def update_order_payment(
        self,
        order_id: str,
        payment_status: PaymentStatus,
        status: OrderStatus,
    ):
        result = await self.order_collection.update_one(
            {
                "_id": ObjectId(order_id)
            },
            {
                "$set": {
                    "payment_status": payment_status,
                    "status": status,
                    "updated_at": datetime.now(
                        timezone.utc
                    ),
                }
            },
        )

        if result.matched_count == 0:
            raise OrderNotFoundException()

        order = await self.order_collection.find_one(
            {
                "_id": ObjectId(order_id)
            }
        )

        return serialize_document(
            order,
            "order_id",
        )