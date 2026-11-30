from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.site import Site
    from app.models.location import Rack
    from app.models.manufacturer import DeviceType
    from app.models.interface import Interface


class Device(SQLModel, table=True):
    __tablename__ = "devices"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    role: str = Field(default="")         # core, distribution, access, server, firewall
    status: str = Field(default="active") # active, planned, offline, decommissioned
    serial: str = Field(default="")
    primary_ip: str = Field(default="")   # mantido "achatado" para exibição rápida

    site_id: Optional[int] = Field(default=None, foreign_key="sites.id")
    site: Optional["Site"] = Relationship(back_populates="devices")

    rack_id: Optional[int] = Field(default=None, foreign_key="racks.id")
    rack: Optional["Rack"] = Relationship(back_populates="devices")

    device_type_id: Optional[int] = Field(default=None, foreign_key="device_types.id")
    device_type_ref: Optional["DeviceType"] = Relationship(back_populates="devices")

    interfaces: List["Interface"] = Relationship(back_populates="device")
