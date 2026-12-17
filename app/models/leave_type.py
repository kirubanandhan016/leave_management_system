"""Leave type database model."""
from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class LeaveType(Base):
    __tablename__ = "leave_types"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    annual_allowance: Mapped[float] = mapped_column(Float, nullable=False)

    balances: Mapped[list["LeaveBalance"]] = relationship(back_populates="leave_type")
    leave_requests: Mapped[list["LeaveRequest"]] = relationship(back_populates="leave_type")
