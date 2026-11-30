from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.device import Device


class Manufacturer(SQLModel, table=True):
    __tablename__ = "manufacturers"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    slug: str = Field(default="")

    device_types: List["DeviceType"] = Relationship(back_populates="manufacturer")


class DeviceType(SQLModel, table=True):
    """Template de hardware (ex: Cisco Catalyst 9300)."""
    __tablename__ = "device_types"

    id: Optional[int] = Field(default=None, primary_key=True)
    model: str = Field(index=True)
    part_number: str = Field(default="")
    u_height: int = Field(default=1)  # unidades de rack
    is_full_depth: bool = Field(default=True)

    manufacturer_id: Optional[int] = Field(default=None, foreign_key="manufacturers.id")
    manufacturer: Optional["Manufacturer"] = Relationship(back_populates="device_types")

    devices: List["Device"] = Relationship(back_populates="device_type_ref")
