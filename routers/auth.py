from fastapi import APIRouter, HTTPException, status
from models.user import UserLogin
from security import generate_jwt, verify_password
from storage import load_db


router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

@router.post("/login_check")
def login_check(user: UserLogin):
    db = load_db()
    for u in db["users"]:
        if user.email.lower() == u["email"].lower() and u["deleted_at"] is None:
            if verify_password(user.password, u["password"]) and u["account_status"]:
                return {"token": generate_jwt(u["id"])}
            break

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect email or password"
    )
