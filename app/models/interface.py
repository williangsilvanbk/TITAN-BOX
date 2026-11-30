from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.device import Device
    from app.models.ipam import IPAddress


class Interface(SQLModel, table=True):
    __tablename__ = "interfaces"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)           # Gi0/1, eth0, Te1/1/1
    if_type: str = Field(default="1000base-t")  # tipo físico
    mac_address: str = Field(default="")
    speed_mbps: int = Field(default=1000)
    mode: str = Field(default="access")     # access, trunk, routed
    enabled: bool = Field(default=True)

    device_id: Optional[int] = Field(default=None, foreign_key="devices.id")
    device: Optional["Device"] = Relationship(back_populates="interfaces")

    ip_addresses: List["IPAddress"] = Relationship(back_populates="interface")
