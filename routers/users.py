from fastapi import APIRouter, HTTPException, Response, status
from fastapi import Depends
from security import hash_password
from storage import load_db, save_db
from uuid import UUID, uuid4
from datetime import datetime
from models.user import User, UserUpdate, UserResponse, UserPatch
from fastapi.encoders import jsonable_encoder
from dependencies import get_current_user

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
def get_me(current_user = Depends(get_current_user)):
    return current_user



@router.get("/", response_model=list[UserResponse])
def get_users(
    role: str | None = None,
    account_status: bool | None = None,
    search: str | None = None
):
    db = load_db()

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


@router.get('/{user_id}', response_model=UserResponse)
def get_user(user_id: UUID):
    db = load_db()
    for u in db["users"] :
        if u["id"] == str(user_id) and u["deleted_at"] is None:
            return u

    raise HTTPException(status_code=404, detail="User not found !")

@router.post("/create")
def register(user: User):
    db = load_db()
    for u in db["users"]:
        if user.email == u["email"]:
            raise HTTPException(status_code=409, detail="An account with this email already exists")

    user.id = uuid4()
    user.roles = ["user"]
    user.created_at = datetime.now()
    user.updated_at = None
    user.deleted_at = None
    user.account_status = True
    user_data = jsonable_encoder(user)
    user_data["password"] = hash_password(user.password)
    db["users"].append(user_data)
    save_db(db)

    return {"message": "User account created successfully !"}

@router.put("/{user_id}")
def update_user(user_id: UUID, user: UserUpdate):
    db = load_db()
    for u in db["users"]:
        if u["id"] == str(user_id) and u["deleted_at"] is None:
            for other_user in db["users"]:
                if (
                        other_user["id"] != str(user_id)
                        and other_user["email"] == user.email
                        and other_user["deleted_at"] is None
                ):
                    raise HTTPException(
                        status_code=409,
                        detail="An account with this email already exists"
                    )
            u.update(jsonable_encoder(user))
            u["updated_at"] = datetime.now().isoformat()
            save_db(db)
            return { "message": "Profile updated successfuy !"}

    raise HTTPException(status_code=404, detail="User not found !")

@router.patch("/{user_id}")
def patch_user(user_id: UUID, user: UserPatch):
    db = load_db()
    for u in db["users"]:
        if u["id"] == str(user_id) and u["deleted_at"] is None:
            update_data = user.model_dump(exclude_unset=True)
            u.update(jsonable_encoder(update_data))
            u["updated_at"] = datetime.now().isoformat()
            save_db(db)
            return {"message":"User updated successfully !"}

    raise HTTPException(status_code=404, detail="User not found !")

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: UUID):
    db = load_db()
    for u in db["users"]:
        if u["id"] == str(user_id) and u["deleted_at"] is None:
            u["deleted_at"] = datetime.now().isoformat()
            u["account_status"] = False
            save_db(db)
            return Response(status_code=status.HTTP_204_NO_CONTENT)
    raise HTTPException(status_code=404, detail="User not found")






