"""Tests for leave management."""
from datetime import date

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
from app.models.employee import Employee
from app.models.leave_balance import LeaveBalance
from app.models.leave_request import LeaveRequest
from app.models.leave_type import LeaveType
from app.services.leave_service import LeaveService


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, autoflush=False)()
    yield session
    session.close()
    Base.metadata.drop_all(engine)


def test_create_request_approve_and_reject(db):
    service = LeaveService(db)
    employee = service.create_employee("Alex", "alex@example.com", "Engineering")
    leave_type = service.create_leave_type("Casual Leave", 12)
    balance = service.create_balance(employee.id, leave_type.id, 2026, 10)

    request = service.create_request(
        employee.id,
        leave_type.id,
        date(2026, 12, 20),
        date(2026, 12, 22),
        "Personal",
    )

    assert request.status == "pending"
    assert request.days == 3
    assert balance.used == 0

    approved = service.update_request_status(request.id, "approved")
    assert approved.status == "approved"
    assert balance.used == 3

    rejected = service.update_request_status(request.id, "rejected")
    assert rejected.status == "rejected"
    assert balance.used == 0


def test_request_rejects_insufficient_balance(db):
    service = LeaveService(db)
    employee = service.create_employee("Sam", "sam@example.com", "Finance")
    leave_type = service.create_leave_type("Medical Leave", 5)
    service.create_balance(employee.id, leave_type.id, 2026, 2)

    with pytest.raises(ValueError, match="Insufficient leave balance"):
        service.create_request(
            employee.id,
            leave_type.id,
            date(2026, 12, 20),
            date(2026, 12, 24),
            None,
        )


def test_request_rejects_overlap(db):
    service = LeaveService(db)
    employee = service.create_employee("Jamie", "jamie@example.com", "HR")
    leave_type = service.create_leave_type("Annual Leave", 20)
    service.create_balance(employee.id, leave_type.id, 2026, 20)

    service.create_request(
        employee.id,
        leave_type.id,
        date(2026, 12, 10),
        date(2026, 12, 12),
        None,
    )

    with pytest.raises(ValueError, match="overlapping"):
        service.create_request(
            employee.id,
            leave_type.id,
            date(2026, 12, 12),
            date(2026, 12, 14),
            None,
        )
