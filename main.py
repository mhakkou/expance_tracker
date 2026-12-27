from fastapi import FastAPI
from routers import auth, category, users, expenses

app = FastAPI()

app.include_router(users.router)
app.include_router(auth.router)
app.include_router(category.router)
app.include_router(expenses.router)