from security import verify_password
from fastapi import APIRouter, HTTPException
from models.user import UserLogin
from storage import load_db
from security import generate_jwt


router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

@router.post("/login_check")
def login_check(user: UserLogin):
    db = load_db()
    for u in db["users"]:
        if user.email == u["email"] and u["deleted_at"] is None:
            is_valid_password = verify_password(user.password, u["password"])
            if is_valid_password :
                if u["account_status"]:
                    return {"token":generate_jwt(u["id"])}
            return {"message": "Incorrect email or password"}

    return HTTPException(status_code=401, detail="Incorrect email or password !")