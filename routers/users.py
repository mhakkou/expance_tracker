from fastapi import APIRouter, Depends, HTTPException, Response, status
from security import hash_password
from storage import load_db, save_db
from uuid import UUID
from datetime import datetime, timezone
from models.user import User, UserCreate, UserPatch, UserResponse, UserUpdate
from fastapi.encoders import jsonable_encoder
from dependencies import get_current_user

router = APIRouter(prefix="/api/v1/users", tags=["users"])


def check_own_account(user_id: UUID, current_user: dict) -> None:
    """Raise a 403 if the logged-in user is not the owner of this account."""
    if current_user["id"] != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only modify your own account"
        )


def check_email_available(db: dict, email: str, user_id: UUID) -> None:
    """Raise a 409 if another active user already has this email."""
    for u in db["users"]:
        if (
            u["id"] != str(user_id)
            and u["email"].lower() == email.lower()
            and u["deleted_at"] is None
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists"
            )


@router.get("/me", response_model=UserResponse)
def get_me(current_user=Depends(get_current_user)):
    return current_user


@router.get("/", response_model=list[UserResponse], dependencies=[Depends(get_current_user)])
def get_users( role: str | None = None, account_status: bool | None = None, search: str | None = None, user = Depends(get_current_user)):
    db = load_db()
    if "admin" not in user["roles"]:
        raise HTTPException(status_code=403, detail="Unauthorized !")
    users = [u for u in db["users"] if u["deleted_at"] is None]

    if role is not None:
        users = [u for u in users if role in u["roles"]]

    if account_status is not None:
        users = [u for u in users if u["account_status"] == account_status]

    if search:
        search = search.lower()
        users = [
            u for u in users
            if search in u["first_name"].lower()
            or search in u["last_name"].lower()
        ]

    return users


@router.get("/{user_id}", response_model=UserResponse, dependencies=[Depends(get_current_user)])
def get_user(user_id: UUID, user = Depends(get_current_user)):
    db = load_db()
    if "admin" not in user["roles"] and str(user_id) != user['id']:
        raise HTTPException(status_code=403, detail="Unauthorized !")
    for u in db["users"]:
        if u["id"] == str(user_id) and u["deleted_at"] is None:
            return u

    raise HTTPException(status_code=404, detail="User not found !")


@router.post("/create")
def register(user: UserCreate):
    db = load_db()
    for u in db["users"]:
        if user.email.lower() == u["email"].lower():
            raise HTTPException(status_code=409, detail="An account with this email already exists")

    new_user = User(**user.model_dump())
    new_user.password = hash_password(user.password)

    db["users"].append(jsonable_encoder(new_user))
    save_db(db)

    return {"message": "User account created successfully !"}


@router.put("/{user_id}")
def update_user(user_id: UUID, user: UserUpdate, current_user=Depends(get_current_user)):
    check_own_account(user_id, current_user)

    db = load_db()
    for u in db["users"]:
        if u["id"] == str(user_id) and u["deleted_at"] is None:
            check_email_available(db, user.email, user_id)

            update_data = user.model_dump()
            update_data["password"] = hash_password(user.password)

            u.update(update_data)
            u["updated_at"] = datetime.now(timezone.utc).isoformat()
            save_db(db)
            return {"message": "Profile updated successfully !"}

    raise HTTPException(status_code=404, detail="User not found !")


@router.patch("/{user_id}")
def patch_user(user_id: UUID, user: UserPatch, current_user=Depends(get_current_user)):
    check_own_account(user_id, current_user)

    db = load_db()
    for u in db["users"]:
        if u["id"] == str(user_id) and u["deleted_at"] is None:
            # Only keep the fields the client actually sent
            update_data = user.model_dump(exclude_unset=True)

            if "email" in update_data:
                check_email_available(db, update_data["email"], user_id)

            if "password" in update_data:
                update_data["password"] = hash_password(update_data["password"])

            u.update(update_data)
            u["updated_at"] = datetime.now(timezone.utc).isoformat()
            save_db(db)
            return {"message": "User updated successfully !"}

    raise HTTPException(status_code=404, detail="User not found !")


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: UUID, current_user=Depends(get_current_user)):
    check_own_account(user_id, current_user)

    db = load_db()
    for u in db["users"]:
        if u["id"] == str(user_id) and u["deleted_at"] is None:
            u["deleted_at"] = datetime.now(timezone.utc).isoformat()
            u["account_status"] = False
            save_db(db)
            return Response(status_code=status.HTTP_204_NO_CONTENT)

    raise HTTPException(status_code=404, detail="User not found !")
