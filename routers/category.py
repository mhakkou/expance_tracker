from fastapi import APIRouter, HTTPException, Response, status, Depends
from dependencies import get_current_user
from models.category import Category, CategoryCreate, CategoryUpdate
from storage import load_db, save_db
from uuid import UUID
from datetime import datetime, timezone
from fastapi.encoders import jsonable_encoder
from typing import List


router = APIRouter(prefix="/api/v1/categories", tags=["categories"])


def check_title_available(
    db: dict,
    title: str,
    user_id: str,
    category_id: UUID | None = None
) -> None:
    """Raise a 409 if another category of this user already has this title."""
    for c in db["categories"]:
        if (
            c["id"] != str(category_id)
            and c["created_by"] == user_id
            and c["title"].lower() == title.lower()
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This category already exists"
            )


# GET ALL CATEGORIES
@router.get("/", response_model=List[Category])
def get_categories(user=Depends(get_current_user)) -> List[Category]:
    db = load_db()

    categories = [
        c for c in db["categories"]
        if c["created_by"] == user["id"]
    ]

    return categories


# GET ONE CATEGORY
@router.get("/{category_id}", response_model=Category)
def get_category(
    category_id: UUID,
    user=Depends(get_current_user)
) -> Category:

    db = load_db()

    for c in db["categories"]:
        if (
            c["id"] == str(category_id)
            and c["created_by"] == user["id"]
        ):
            return c

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Category not found"
    )


# CREATE CATEGORY
@router.post("/", response_model=Category, status_code=status.HTTP_201_CREATED)
def create_category(
    category: CategoryCreate,
    user=Depends(get_current_user)
) -> Category:

    db = load_db()

    check_title_available(db, category.title, user["id"])

    new_category = Category(**category.model_dump(), created_by=user["id"])

    db["categories"].append(jsonable_encoder(new_category))
    save_db(db)

    return new_category


# UPDATE CATEGORY
@router.put("/{category_id}", response_model=Category)
def update_category(
    category_id: UUID,
    category: CategoryUpdate,
    user=Depends(get_current_user)
) -> Category:

    db = load_db()

    for c in db["categories"]:
        if (
            c["id"] == str(category_id)
            and c["created_by"] == user["id"]
        ):

            # Only keep the fields the client actually sent
            update_data = category.model_dump(exclude_unset=True)

            if "title" in update_data:
                check_title_available(db, update_data["title"], user["id"], category_id)

            c.update(update_data)
            c["updated_at"] = datetime.now(timezone.utc).isoformat()

            save_db(db)

            return c

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Category not found"
    )


# DELETE CATEGORY
@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: UUID,
    user=Depends(get_current_user)
):
    db = load_db()
    for c in db["categories"]:
        if c["id"] == str(category_id) and c["created_by"] == user["id"]:
            for e in db["expenses"]:
                if e["category"] == c["id"]:
                    raise HTTPException(status_code=409, detail="Category cannot be removed, one or more expenses uses it !")
            db["categories"].remove(c)
            save_db(db)
            return Response(status_code=status.HTTP_204_NO_CONTENT)
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Category not found"
    )
