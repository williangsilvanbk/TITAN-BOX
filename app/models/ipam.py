from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.interface import Interface


class VRF(SQLModel, table=True):
    __tablename__ = "vrfs"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    rd: str = Field(default="")
    description: str = Field(default="")

    prefixes: List["Prefix"] = Relationship(back_populates="vrf")


class Prefix(SQLModel, table=True):
    __tablename__ = "prefixes"

    id: Optional[int] = Field(default=None, primary_key=True)
    prefix: str = Field(index=True)
    description: str = Field(default="")
    status: str = Field(default="active")

    vrf_id: Optional[int] = Field(default=None, foreign_key="vrfs.id")
    vrf: Optional["VRF"] = Relationship(back_populates="prefixes")

    ip_addresses: List["IPAddress"] = Relationship(back_populates="prefix")


class IPAddress(SQLModel, table=True):
    __tablename__ = "ip_addresses"

    id: Optional[int] = Field(default=None, primary_key=True)
    address: str = Field(index=True)
    status: str = Field(default="active")
    dns_name: str = Field(default="")

    interface_id: Optional[int] = Field(default=None, foreign_key="interfaces.id")
    interface: Optional["Interface"] = Relationship(back_populates="ip_addresses")

    prefix_id: Optional[int] = Field(default=None, foreign_key="prefixes.id")
    prefix: Optional["Prefix"] = Relationship(back_populates="ip_addresses")
