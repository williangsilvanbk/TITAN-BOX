from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.site import Site
    from app.models.device import Device


class Location(SQLModel, table=True):
    """Andar, sala, prédio dentro de um Site."""
    __tablename__ = "locations"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    description: str = Field(default="")

    site_id: Optional[int] = Field(default=None, foreign_key="sites.id")
    site: Optional["Site"] = Relationship(back_populates="locations")

    racks: List["Rack"] = Relationship(back_populates="location")


class Rack(SQLModel, table=True):
    __tablename__ = "racks"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    height_units: int = Field(default=42)   # 42U padrão
    description: str = Field(default="")

    location_id: Optional[int] = Field(default=None, foreign_key="locations.id")
    location: Optional["Location"] = Relationship(back_populates="racks")

    devices: List["Device"] = Relationship(back_populates="rack")
