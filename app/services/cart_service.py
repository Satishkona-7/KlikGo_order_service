from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.exceptions import (
    CartItemNotFoundException,
    CartNotFoundException,
)
from app.services.product_client import get_product
from app.utils.helpers import (
    calculate_cart_totals,
    serialize_document,
)


class CartService:

    def __init__(
        self,
        db: AsyncIOMotorDatabase,
    ):
        self.collection = db["carts"]

    async def get_cart(
        self,
        user_id: str,
    ):
        cart = await self.collection.find_one(
            {
                "user_id": user_id
            }
        )

        if not cart:
            raise CartNotFoundException()

        return serialize_document(cart,"cart_id",)

    async def add_to_cart(
        self,
        user_id: str,
        product_id: str,
        quantity: int,
    ):
        cart = await self.collection.find_one(
            {
                "user_id": user_id
            }
        )

        product = await get_product(product_id)

        item = {
            "product_id": product["id"],
            "product_name": product["name"],
            "product_image": product["image_url"],
            "price": product["selling_price"],
            "quantity": quantity,
            "total": product["selling_price"] * quantity,
        }

        now = datetime.now(timezone.utc)

        if cart:

            updated = False

            for cart_item in cart["items"]:

                if cart_item["product_id"] == product["id"]:

                    cart_item["quantity"] += quantity
                    cart_item["total"] = (
                        cart_item["price"]
                        * cart_item["quantity"]
                    )

                    updated = True
                    break

            if not updated:
                cart["items"].append(item)

            cart.update(
                calculate_cart_totals(cart["items"])
            )

            cart["updated_at"] = now

            await self.collection.update_one(
                {
                    "_id": cart["_id"]
                },
                {
                    "$set": cart
                },
            )

            cart = await self.collection.find_one(
                {
                    "_id": cart["_id"]
                }
            )

            return serialize_document(cart,"cart_id",)

        new_cart = {
            "user_id": user_id,
            "items": [item],
            "created_at": now,
            "updated_at": now,
        }

        new_cart.update(
            calculate_cart_totals(new_cart["items"])
        )

        result = await self.collection.insert_one(
            new_cart
        )

        cart = await self.collection.find_one(
            {
                "_id": result.inserted_id
            }
        )

        return serialize_document(cart,"cart_id",)

    async def update_quantity(
        self,
        user_id: str,
        product_id: str,
        quantity: int,
    ):
        cart = await self.collection.find_one(
            {
                "user_id": user_id
            }
        )

        if not cart:
            raise CartNotFoundException()

        updated = False

        for item in cart["items"]:

            if item["product_id"] == product_id:

                item["quantity"] = quantity
                item["total"] = (
                    item["price"] * quantity
                )

                updated = True
                break

        if not updated:
            raise CartItemNotFoundException()

        cart.update(
            calculate_cart_totals(cart["items"])
        )

        cart["updated_at"] = datetime.now(
            timezone.utc
        )

        await self.collection.update_one(
            {
                "_id": cart["_id"]
            },
            {
                "$set": cart
            },
        )

        cart = await self.collection.find_one(
            {
                "_id": cart["_id"]
            }
        )

        return serialize_document(cart,"cart_id",)

    async def remove_item(
        self,
        user_id: str,
        product_id: str,
    ):
        cart = await self.collection.find_one(
            {
                "user_id": user_id
            }
        )

        if not cart:
            raise CartNotFoundException()

        if not any(
            item["product_id"] == product_id
            for item in cart["items"]
        ):
            raise CartItemNotFoundException()

        cart["items"] = [
            item
            for item in cart["items"]
            if item["product_id"] != product_id
        ]

        cart.update(
            calculate_cart_totals(cart["items"])
        )

        cart["updated_at"] = datetime.now(
            timezone.utc
        )

        await self.collection.update_one(
            {
                "_id": cart["_id"]
            },
            {
                "$set": cart
            },
        )

        cart = await self.collection.find_one(
            {
                "_id": cart["_id"]
            }
        )

        return serialize_document(cart,"cart_id",)

    async def clear_cart(
        self,
        user_id: str,
    ):
        result = await self.collection.delete_one(
            {
                "user_id": user_id
            }
        )

        if result.deleted_count == 0:
            raise CartNotFoundException()

        return {
            "message": "Cart cleared successfully."
        }