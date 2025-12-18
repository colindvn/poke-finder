"""
Pydantic schemas for poke-finder data validation.

This module defines Pydantic models for validating structured data before it is
ingested into the database.

It mirrors `scripts/models.py` and the table documentation in `docs/data.md`.
"""

from __future__ import annotations

import re
from typing import Optional

from pydantic import BaseModel, Field, field_validator, model_validator


_GENDER_MAP = {
    "male": "Male",
    "m": "Male",
    "female": "Female",
    "f": "Female",
    "none": "None",
    "n": "None",
}


def _normalize_non_empty_str(v: str, *, field_name: str, max_len: int) -> str:
    v = v.strip()
    if not v:
        raise ValueError(f"{field_name} cannot be empty")
    if len(v) > max_len:
        raise ValueError(f"{field_name} must be {max_len} characters or less, got {len(v)}")
    return v


def _validate_urlish(v: str, *, field_name: str) -> str:
    v = v.strip()
    if not v:
        raise ValueError(f"{field_name} cannot be empty")
    # Accept typical absolute URLs and also relative paths (some scrapers store those).
    if not (re.match(r"^https?://", v) or v.startswith("/")):
        raise ValueError(
            f"{field_name} must look like a URL (http(s)://...) or a relative path (/...)"
        )
    return v


class RegionSchema(BaseModel):
    """
    Pydantic model for `regions`.

    Represents a game region (e.g. Sinnoh) and its version number.
    Mirrors `Region` in `scripts/models.py`.
    """

    region_name: str = Field(
        ...,
        max_length=50,
        description="Original region name (e.g., 'Sinnoh', 'Johto'), max 50 chars",
    )
    region_version: int = Field(
        ...,
        ge=0,
        description="Region version (e.g. Johto: 1, Sinnoh: 4...)",
    )

    @field_validator("region_name")
    @classmethod
    def validate_region_name(cls, v: str) -> str:
        return _normalize_non_empty_str(v, field_name="region_name", max_len=50)

    @field_validator("region_version")
    @classmethod
    def validate_region_version(cls, v: int) -> int:
        if v < 0:
            raise ValueError("region_version must be >= 0")
        return v

    class Config:
        """Pydantic configuration."""

        frozen = False
        validate_assignment = True


class PokemonSchema(BaseModel):
    """
    Pydantic model for `pokemons`.

    Represents core information about a pokemon in a specific region.
    Mirrors `Pokemon` in `scripts/models.py`.
    """

    region_id: int = Field(..., ge=1, description="Foreign key to regions.id")
    pokedex_regional_number: int = Field(..., ge=0, description="Regional pokedex number (>= 0)")
    pokedex_national_number: int = Field(..., ge=0, description="National pokedex number (>= 0)")
    pokemon_name: str = Field(..., max_length=50, description="Pokemon name, max 50 chars")
    pokemon_gender: str = Field(..., max_length=10, description="Pokemon gender (Male/Female/None)")
    is_shiny: bool = Field(default=False, description="Whether the pokemon is shiny")
    pokemon_url: str = Field(..., description="Reference page URL")

    @field_validator("region_id")
    @classmethod
    def validate_region_id(cls, v: int) -> int:
        if v < 1:
            raise ValueError("region_id must be >= 1")
        return v

    @field_validator("pokedex_regional_number", "pokedex_national_number")
    @classmethod
    def validate_pokedex_numbers(cls, v: int, info) -> int:
        if v < 0:
            raise ValueError(f"{info.field_name} must be >= 0")
        return v

    @field_validator("pokemon_name")
    @classmethod
    def validate_pokemon_name(cls, v: str) -> str:
        return _normalize_non_empty_str(v, field_name="pokemon_name", max_len=50)

    @field_validator("pokemon_gender")
    @classmethod
    def validate_pokemon_gender(cls, v: str) -> str:
        v = _normalize_non_empty_str(v, field_name="pokemon_gender", max_len=10)
        mapped = _GENDER_MAP.get(v.lower())
        if mapped is None:
            raise ValueError("pokemon_gender must be one of: Male, Female, None")
        return mapped

    @field_validator("pokemon_url")
    @classmethod
    def validate_pokemon_url(cls, v: str) -> str:
        return _validate_urlish(v, field_name="pokemon_url")

    class Config:
        """Pydantic configuration."""

        frozen = False
        validate_assignment = True


class SpawnConditionSchema(BaseModel):
    """
    Pydantic model for `spawn_conditions`.

    Indicates spawn conditions for a pokemon in a given location with a given probability.
    Mirrors `SpawnCondition` in `scripts/models.py`.
    """

    region_id: int = Field(..., ge=1, description="Foreign key to regions.id")
    pokemon_id: int = Field(..., ge=1, description="Foreign key to pokemons.id")

    location_name: str = Field(..., max_length=50, description="Location name, max 50 chars")
    location_type: str = Field(..., max_length=50, description="Location type, max 50 chars")
    period_of_day: str = Field(
        ..., max_length=10, description="Day period (e.g. day, night, M/J/N)"
    )
    location_url: str = Field(..., description="Reference page URL")

    spawn_probability: int = Field(..., ge=0, le=100, description="Spawn probability (0-100)")
    spawn_level: str = Field(
        ..., max_length=10, description="Spawn level (e.g. 17, 10-11), max 10 chars"
    )

    is_special_conditions: bool = Field(
        default=False, description="Whether special conditions apply"
    )
    additional_notes: Optional[str] = Field(
        default=None, max_length=50, description="Notes about special conditions, max 50 chars"
    )

    @field_validator("region_id", "pokemon_id")
    @classmethod
    def validate_fk_ids(cls, v: int, info) -> int:
        if v < 1:
            raise ValueError(f"{info.field_name} must be >= 1")
        return v

    @field_validator("location_name", "location_type")
    @classmethod
    def validate_location_fields(cls, v: str, info) -> str:
        return _normalize_non_empty_str(v, field_name=info.field_name, max_len=50)

    @field_validator("period_of_day")
    @classmethod
    def validate_period_of_day(cls, v: str) -> str:
        v = _normalize_non_empty_str(v, field_name="period_of_day", max_len=10)
        # Normalize common values without being overly strict.
        if len(v) == 1:
            return v.upper()
        return v.lower()

    @field_validator("location_url")
    @classmethod
    def validate_location_url(cls, v: str) -> str:
        return _validate_urlish(v, field_name="location_url")

    @field_validator("spawn_probability")
    @classmethod
    def validate_spawn_probability(cls, v: int) -> int:
        if v < 0 or v > 100:
            raise ValueError("spawn_probability must be between 0 and 100")
        return v

    @field_validator("spawn_level")
    @classmethod
    def validate_spawn_level(cls, v: str) -> str:
        v = _normalize_non_empty_str(v, field_name="spawn_level", max_len=10)
        m = re.match(r"^(?P<lo>\d{1,3})(-(?P<hi>\d{1,3}))?$", v)
        if not m:
            raise ValueError("spawn_level must look like '17' or '10-11'")
        lo = int(m.group("lo"))
        hi = int(m.group("hi")) if m.group("hi") is not None else lo
        if lo <= 0 or hi <= 0:
            raise ValueError("spawn_level values must be positive integers")
        if lo > hi:
            raise ValueError("spawn_level range must be ascending (e.g. 10-11, not 11-10)")
        return v

    @field_validator("additional_notes")
    @classmethod
    def validate_additional_notes(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        if len(v) > 50:
            raise ValueError(f"additional_notes must be 50 characters or less, got {len(v)}")
        return v

    @model_validator(mode="after")
    def validate_special_conditions_notes(self):
        if self.is_special_conditions and not self.additional_notes:
            raise ValueError("additional_notes is required when is_special_conditions is True")
        return self

    class Config:
        """Pydantic configuration."""

        frozen = False
        validate_assignment = True
