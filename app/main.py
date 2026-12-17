 
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.connection import Base, engine
from app.routes.leave import router as leave_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Import all models before creating tables.
    from app.models import employee, leave_balance, leave_request, leave_type  # noqa: F401

    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Leave Management System",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(leave_router)


@app.get("/")
def home():
    return {"message": "Leave Management API is running"}