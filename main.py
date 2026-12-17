from fastapi import FastAPI
from sqlalchemy import text
from app.database.connection import engine

app = FastAPI(
    title="Leave Management System",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Leave Management API is running"
    }


@app.get("/database-check")
def database_check():

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT version()")
            )

            version = result.scalar()

        return {
            "status": "success",
            "database": "PostgreSQL Connected",
            "version": version
        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }