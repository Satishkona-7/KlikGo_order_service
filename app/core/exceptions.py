from fastapi import HTTPException, status


class CartNotFoundException(HTTPException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart not found.",
        )


class CartItemNotFoundException(HTTPException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found.",
        )


class ProductNotFoundException(HTTPException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found.",
        )


class ProductInactiveException(HTTPException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product is inactive.",
        )


class InvalidQuantityException(HTTPException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid quantity.",
        )


class EmptyCartException(HTTPException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart is empty.",
        )


class OrderNotFoundException(HTTPException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found.",
        )


class OrderAlreadyCancelledException(HTTPException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is already cancelled.",
        )


class InvalidTokenException(HTTPException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token.",
        )


class UnauthorizedException(HTTPException):

    def __init__(
        self,
        detail: str = "Unauthorized.",
    ):

        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
        )