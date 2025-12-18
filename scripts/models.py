"""
SQLAlchemy models for pokemon spawning probabilities.

This module defines three main models:
- **Regions**: Core information of a region
- **Pokemons**: Core information of a pokemon
- **SpawnConditions**: Indicates the conditions of a pokemon spawning on a
specific route with specific probability.
"""

from sqlalchemy import (
    Boolean,
    Column,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Region(Base):
    """
    Core information of a region
    """

    __tablename__ = "regions"

    # Primary key
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Region identification
    region_name = Column(String(50), nullable=False, index=True)
    region_version = Column(Integer, nullable=False, index=True)

    # Relationships
    pokemons = relationship("Pokemon", back_populates="region", cascade="all, delete-orphan")
    spawn_conditions = relationship(
        "SpawnCondition", back_populates="region", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Region(id={self.id}, region_name='{self.region_name}',\
              region_version='{self.region_version}')"


class Pokemon(Base):
    """
    Core information of a pokemon
    """

    __tablename__ = "pokemons"

    # Primary key
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Foreign key to regions
    region_id = Column(
        Integer, ForeignKey("regions.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Pokemon information
    pokedex_regional_number = Column(Integer, nullable=False)
    pokemex_national_number = Column(Integer, nullable=False)
    pokemon_name = Column(String(50), nullable=False)
    pokemon_gender = Column(String(10), nullable=False)
    is_shiny = Column(Boolean, nullable=False, default=False, server_default="false")
    pokemon_url = Column(Text, nullable=False)

    # Relationships
    regions = relationship("Region", back_populates="pokemons")
    spawn_conditions = relationship(
        "SpawnCondition", back_populates="pokemons", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Pokemon(id={self.id}, region_id={self.region_id}, \
            pokemon_name='{self.pokemon_name}, is_shiny={self.is_shiny})"


class SpawnCondition(Base):
    """
    Indicates the conditions of a pokemon spawning on a
    specific route with specific probability.
    """

    __tablename__ = "spawn_conditions"

    # Primary key
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Foreign keys
    region_id = Column(
        Integer, ForeignKey("regions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    pokemon_id = Column(
        Integer, ForeignKey("pokemons.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Location informations
    location_name = Column(String(50), nullable=False)
    location_type = Column(String(50), nullable=False)
    period_of_day = Column(String(10), nullable=False)
    location_url = Column(Text, nullable=False)

    # Spawn informations
    spawn_probability = Column(Integer, nullable=False)
    spawn_level = Column(String(10), nullable=False)

    # Additional informations
    is_special_conditions = Column(Boolean, nullable=False, default=False, server_default="false")
    additional_notes = Column(String(50))

    # Relationships
    regions = relationship("Region", back_populates="spawn_conditions")
    pokemons = relationship("Pokemon", back_populates="spawn_conditions")

    def __repr__(self) -> str:
        return f"<SpawnCondition(id={self.id}, region_id={self.region_id},\
              pokemon_id='{self.pokemon_id}, location_name={self.location_name})"
