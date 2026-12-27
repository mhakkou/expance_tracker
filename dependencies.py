from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from security import decode_token
from storage import load_db
from uuid import UUID


bearer_scheme = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    token = credentials.credentials
    decoded_token = decode_token(token)

    if not decoded_token:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user_id = decoded_token.get("sub")

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    try:
        user_id = str(UUID(user_id))
    except (ValueError, TypeError, AttributeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    db = load_db()

    for user in db["users"]:
        if user["id"] == user_id:

            if not user["account_status"]:
                raise HTTPException(
                    status_code=403,
                    detail="Account suspended"
                )

            if user["deleted_at"] is not None:
                raise HTTPException(
                    status_code=401,
                    detail="Invalid credentials"
                )

            return user

    raise HTTPException(
        status_code=401,
        detail="Invalid credentials"
    )
