from bson import ObjectId
import uuid


def generate_order_number() -> str:
    return f"ORD-{uuid.uuid4().hex[:10].upper()}"


def calculate_cart_totals(items: list) -> dict:
    subtotal = sum(item["total"] for item in items)

    discount = 0.0
    tax = 0.0
    shipping_charge = 0.0

    grand_total = (
        subtotal
        - discount
        + tax
        + shipping_charge
    )

    return {
        "subtotal": subtotal,
        "discount": discount,
        "tax": tax,
        "shipping_charge": shipping_charge,
        "grand_total": grand_total,
    }


def serialize_document(
    document: dict | None,
    id_field: str = "id",
):
    if document is None:
        return None

    document[id_field] = str(document.pop("_id"))

    return document


def serialize_documents(
    documents: list,
    id_field: str = "id",
):
    return [
        serialize_document(document, id_field)
        for document in documents
    ]