from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import ExpiredSignatureError, JWTError, jwt

from app.core.config import settings
from app.core.exceptions import (
    InvalidTokenException,
    UnauthorizedException,
)

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            issuer=settings.JWT_ISSUER,
        )

        user_id = payload.get("sub")
        email = payload.get("email")
        role = payload.get("role")
        token_type = payload.get("type")

        if not user_id:
            raise UnauthorizedException()

        if token_type != "access":
            raise InvalidTokenException()

        return {
            "id": user_id,
            "email": email,
            "role": role,
        }

    except ExpiredSignatureError:
        raise UnauthorizedException(
            detail="Token has expired."
        )

    except JWTError:
        raise InvalidTokenException()