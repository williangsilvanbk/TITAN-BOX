from typing import Optional
from sqlmodel import SQLModel, Field


class Cable(SQLModel, table=True):
    """Conexão física entre duas interfaces."""
    __tablename__ = "cables"

    id: Optional[int] = Field(default=None, primary_key=True)
    label: str = Field(default="")
    cable_type: str = Field(default="cat6")    # cat6, cat6a, fiber-os2, fiber-om4, dac
    length_m: float = Field(default=0.0)
    color: str = Field(default="")

    a_interface_id: int = Field(foreign_key="interfaces.id")
    b_interface_id: int = Field(foreign_key="interfaces.id")
