from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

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

static_dir = Path(__file__).parent / "static"
app.mount("/ui", StaticFiles(directory=static_dir, html=True), name="frontend")


@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse(url="/ui/")