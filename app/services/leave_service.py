"""Leave management business logic."""
from datetime import date
from sqlalchemy.orm import Session

from app.repositories.leave_repository import LeaveRepository


class LeaveService:
    def __init__(self, db: Session):
        self.repository = LeaveRepository(db)

    def create_employee(self, name: str, email: str, department: str):
        existing = next(
            (employee for employee in self.repository.list_employees() if employee.email.lower() == email.lower()),
            None,
        )
        if existing:
            raise ValueError("An employee with this email already exists")
        return self.repository.create_employee(name, email, department)

    def create_leave_type(self, name: str, annual_allowance: float):
        if any(leave_type.name.lower() == name.lower() for leave_type in self.repository.list_leave_types()):
            raise ValueError("A leave type with this name already exists")
        return self.repository.create_leave_type(name, annual_allowance)

    def create_balance(self, employee_id: int, leave_type_id: int, year: int, allocated: float):
        if not self.repository.get_employee(employee_id):
            raise ValueError("Employee not found")
        if not self.repository.get_leave_type(leave_type_id):
            raise ValueError("Leave type not found")
        if self.repository.get_balance(employee_id, leave_type_id, year):
            raise ValueError("Balance already exists for this employee, leave type, and year")
        return self.repository.create_balance(employee_id, leave_type_id, year, allocated)

    def create_request(
        self,
        employee_id: int,
        leave_type_id: int,
        start_date: date,
        end_date: date,
        reason: str | None,
    ):
        if end_date < start_date:
            raise ValueError("end_date cannot be before start_date")
        if not self.repository.get_employee(employee_id):
            raise ValueError("Employee not found")
        if not self.repository.get_leave_type(leave_type_id):
            raise ValueError("Leave type not found")

        year = start_date.year
        if end_date.year != year:
            raise ValueError("A leave request must stay within one calendar year")

        balance = self.repository.get_balance(employee_id, leave_type_id, year)
        if not balance:
            raise ValueError("No leave balance exists for this employee and year")

        days = float((end_date - start_date).days + 1)
        if balance.allocated - balance.used < days:
            raise ValueError("Insufficient leave balance")
        if self.repository.has_overlapping_request(employee_id, leave_type_id, start_date, end_date):
            raise ValueError("An overlapping leave request already exists")

        return self.repository.create_request(
            employee_id,
            leave_type_id,
            start_date,
            end_date,
            days,
            reason,
        )

    def update_request_status(self, request_id: int, status: str):
        request = self.repository.get_request(request_id)
        if not request:
            raise ValueError("Leave request not found")
        if status not in {"pending", "approved", "rejected"}:
            raise ValueError("Invalid leave request status")
        if request.status == status:
            return request

        balance = self.repository.get_balance(
            request.employee_id,
            request.leave_type_id,
            request.start_date.year,
        )
        if not balance:
            raise ValueError("Leave balance not found")

        if status == "approved":
            if balance.allocated - balance.used < request.days:
                raise ValueError("Insufficient leave balance")
            if request.status != "approved":
                balance.used += request.days
        elif status == "rejected":
            if request.status == "approved":
                balance.used = max(0.0, balance.used - request.days)
        elif request.status == "approved":
            balance.used = max(0.0, balance.used - request.days)

        request.status = status
        self.repository.save()
        return request
