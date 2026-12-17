"""Leave data repository."""
from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.models.leave_balance import LeaveBalance
from app.models.leave_request import LeaveRequest
from app.models.leave_type import LeaveType


class LeaveRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_employee(self, employee_id: int) -> Employee | None:
        return self.db.get(Employee, employee_id)

    def list_employees(self) -> list[Employee]:
        return list(self.db.scalars(select(Employee).order_by(Employee.id)))

    def create_employee(self, name: str, email: str, department: str) -> Employee:
        employee = Employee(name=name, email=email, department=department)
        self.db.add(employee)
        self.db.commit()
        self.db.refresh(employee)
        return employee

    def get_leave_type(self, leave_type_id: int) -> LeaveType | None:
        return self.db.get(LeaveType, leave_type_id)

    def list_leave_types(self) -> list[LeaveType]:
        return list(self.db.scalars(select(LeaveType).order_by(LeaveType.id)))

    def create_leave_type(self, name: str, annual_allowance: float) -> LeaveType:
        leave_type = LeaveType(name=name, annual_allowance=annual_allowance)
        self.db.add(leave_type)
        self.db.commit()
        self.db.refresh(leave_type)
        return leave_type

    def get_balance(self, employee_id: int, leave_type_id: int, year: int) -> LeaveBalance | None:
        return self.db.scalar(
            select(LeaveBalance).where(
                LeaveBalance.employee_id == employee_id,
                LeaveBalance.leave_type_id == leave_type_id,
                LeaveBalance.year == year,
            )
        )

    def list_balances(self, employee_id: int | None = None) -> list[LeaveBalance]:
        statement = select(LeaveBalance).order_by(LeaveBalance.id)
        if employee_id is not None:
            statement = statement.where(LeaveBalance.employee_id == employee_id)
        return list(self.db.scalars(statement))

    def create_balance(
        self,
        employee_id: int,
        leave_type_id: int,
        year: int,
        allocated: float,
    ) -> LeaveBalance:
        balance = LeaveBalance(
            employee_id=employee_id,
            leave_type_id=leave_type_id,
            year=year,
            allocated=allocated,
            used=0.0,
        )
        self.db.add(balance)
        self.db.commit()
        self.db.refresh(balance)
        return balance

    def has_overlapping_request(
        self,
        employee_id: int,
        leave_type_id: int,
        start_date: date,
        end_date: date,
    ) -> bool:
        return (
            self.db.scalar(
                select(LeaveRequest).where(
                    LeaveRequest.employee_id == employee_id,
                    LeaveRequest.leave_type_id == leave_type_id,
                    LeaveRequest.status != "rejected",
                    LeaveRequest.start_date <= end_date,
                    LeaveRequest.end_date >= start_date,
                )
            )
            is not None
        )

    def create_request(
        self,
        employee_id: int,
        leave_type_id: int,
        start_date: date,
        end_date: date,
        days: float,
        reason: str | None,
    ) -> LeaveRequest:
        request = LeaveRequest(
            employee_id=employee_id,
            leave_type_id=leave_type_id,
            start_date=start_date,
            end_date=end_date,
            days=days,
            reason=reason,
            status="pending",
        )
        self.db.add(request)
        self.db.commit()
        self.db.refresh(request)
        return request

    def get_request(self, request_id: int) -> LeaveRequest | None:
        return self.db.get(LeaveRequest, request_id)

    def list_requests(self, employee_id: int | None = None) -> list[LeaveRequest]:
        statement = select(LeaveRequest).order_by(LeaveRequest.id)
        if employee_id is not None:
            statement = statement.where(LeaveRequest.employee_id == employee_id)
        return list(self.db.scalars(statement))

    def save(self) -> None:
        self.db.commit()
