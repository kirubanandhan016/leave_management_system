"""Leave API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.leave_balance import LeaveBalanceCreate, LeaveBalanceResponse
from app.schemas.leave_request import (
    LeaveRequestCreate,
    LeaveRequestResponse,
    LeaveRequestStatusUpdate,
)
from app.schemas.leave_type import LeaveTypeCreate, LeaveTypeResponse
from app.services.leave_service import LeaveService

router = APIRouter(tags=["leave"])


class EmployeeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    department: str = Field(min_length=1, max_length=100)


class EmployeeResponse(EmployeeCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


def service(db: Session) -> LeaveService:
    return LeaveService(db)


@router.post("/employees", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(payload: EmployeeCreate, db: Session = Depends(get_db)):
    try:
        return service(db).create_employee(payload.name, payload.email, payload.department)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@router.get("/employees", response_model=list[EmployeeResponse])
def list_employees(db: Session = Depends(get_db)):
    return service(db).repository.list_employees()


@router.post("/leave-types", response_model=LeaveTypeResponse, status_code=status.HTTP_201_CREATED)
def create_leave_type(payload: LeaveTypeCreate, db: Session = Depends(get_db)):
    try:
        return service(db).create_leave_type(payload.name, payload.annual_allowance)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@router.get("/leave-types", response_model=list[LeaveTypeResponse])
def list_leave_types(db: Session = Depends(get_db)):
    return service(db).repository.list_leave_types()


@router.post("/leave-balances", response_model=LeaveBalanceResponse, status_code=status.HTTP_201_CREATED)
def create_leave_balance(payload: LeaveBalanceCreate, db: Session = Depends(get_db)):
    try:
        return service(db).create_balance(
            payload.employee_id,
            payload.leave_type_id,
            payload.year,
            payload.allocated,
        )
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@router.get("/leave-balances", response_model=list[LeaveBalanceResponse])
def list_leave_balances(employee_id: int | None = None, db: Session = Depends(get_db)):
    return service(db).repository.list_balances(employee_id)


@router.post("/leave-requests", response_model=LeaveRequestResponse, status_code=status.HTTP_201_CREATED)
def create_leave_request(payload: LeaveRequestCreate, db: Session = Depends(get_db)):
    try:
        return service(db).create_request(
            payload.employee_id,
            payload.leave_type_id,
            payload.start_date,
            payload.end_date,
            payload.reason,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.get("/leave-requests", response_model=list[LeaveRequestResponse])
def list_leave_requests(employee_id: int | None = None, db: Session = Depends(get_db)):
    return service(db).repository.list_requests(employee_id)


@router.patch("/leave-requests/{request_id}/status", response_model=LeaveRequestResponse)
def update_leave_request_status(
    request_id: int,
    payload: LeaveRequestStatusUpdate,
    db: Session = Depends(get_db),
):
    try:
        return service(db).update_request_status(request_id, payload.status)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
