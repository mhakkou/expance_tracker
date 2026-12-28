from fastapi import APIRouter, HTTPException, Response, status, Depends
from dependencies import get_current_user
from models.expense import Expense, ExpenseCreate, ExpenseUpdate
from storage import load_db, save_db
from uuid import UUID
from datetime import datetime, timezone
from fastapi.encoders import jsonable_encoder
from typing import List


router = APIRouter(prefix="/api/v1/expenses", tags=["expenses"])

def category_exists(db, category_id: UUID, user) -> bool:
    return any(
        category["id"] == str(category_id)
        for category in db["categories"]
        if category["created_by"] == str(user["id"])
    )

@router.get("/", response_model=List[Expense])
def get_expenses(user = Depends(get_current_user)) -> List[Expense]:
    db = load_db()
    expenses = [e for e in db["expenses"] if e["created_by"] == user["id"]]
    return expenses


@router.get("/{expense_id}", response_model=Expense)
def get_single_expense(expense_id: UUID, user= Depends(get_current_user)) -> Expense:
    db = load_db()
    for e in db["expenses"]:
        if e["id"] == str(expense_id) and e["created_by"] == str(user["id"]):
            return e

    raise HTTPException(status_code=404, detail="Expense not found !")

@router.post("/create", response_model=Expense)
def add_expense(expense: ExpenseCreate, user= Depends(get_current_user)) -> Expense:
    db = load_db()
    if not category_exists(db, expense.category, user):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    new_expense = Expense(**expense.model_dump(), created_by=user["id"])
    db["expenses"].append(jsonable_encoder(new_expense))
    save_db(db)
    return new_expense

@router.put("/update/{expense_id}", response_model=Expense)
def update_expense( expense_id: UUID, expense: ExpenseUpdate, user=Depends(get_current_user)) -> Expense:
    db = load_db()
    for e in db["expenses"]:
        if e["id"] == str(expense_id) and e["created_by"] == str(user["id"]):
            expense_data = expense.model_dump(exclude_unset=True)
            if "category" in expense_data:
                if not category_exists(db, expense_data["category"], user):
                    raise HTTPException( status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
            expense_data = jsonable_encoder(expense_data)
            e.update(expense_data)
            e["updated_at"] = datetime.now(timezone.utc).isoformat()
            save_db(db)
            return e
    raise HTTPException( status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found" )

@router.delete("/delete/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(expense_id: UUID, user = Depends(get_current_user)):
    db = load_db()
    for e in db["expenses"]:
        if e["id"] == str(expense_id) and e["created_by"] == user["id"]:
            db["expenses"].remove(e)
            save_db(db)
            return Response(status_code=status.HTTP_204_NO_CONTENT)

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Expense not found"
    )
