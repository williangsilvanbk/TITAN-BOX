from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.region import Region
    from app.models.location import Location
    from app.models.device import Device


class Site(SQLModel, table=True):
    __tablename__ = "sites"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    slug: str = Field(default="", index=True)
    description: str = Field(default="")
    prefix: str = Field(default="")  # prefixo "resumo" exibido no dashboard

    region_id: Optional[int] = Field(default=None, foreign_key="regions.id")
    region: Optional["Region"] = Relationship(back_populates="sites")

    locations: List["Location"] = Relationship(back_populates="site")
    devices: List["Device"] = Relationship(back_populates="site")
