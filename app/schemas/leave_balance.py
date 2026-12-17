"""Leave balance API schemas."""
from pydantic import BaseModel, ConfigDict, Field, computed_field


class LeaveBalanceCreate(BaseModel):
    employee_id: int = Field(gt=0)
    leave_type_id: int = Field(gt=0)
    year: int = Field(ge=2000, le=2100)
    allocated: float = Field(ge=0)


class LeaveBalanceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: int
    leave_type_id: int
    year: int
    allocated: float
    used: float

    @computed_field
    @property
    def remaining(self) -> float:
        return self.allocated - self.used
