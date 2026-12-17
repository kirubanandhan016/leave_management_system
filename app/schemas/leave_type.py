"""Leave type API schemas."""
from pydantic import BaseModel, ConfigDict, Field


class LeaveTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    annual_allowance: float = Field(gt=0)


class LeaveTypeResponse(LeaveTypeCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
