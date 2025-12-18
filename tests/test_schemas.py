from __future__ import annotations
import pytest
from scripts.schemas import PokemonSchema, RegionSchema, SpawnConditionSchema


def test_region_schema_validates_and_strips():
    s = RegionSchema(region_name="  Sinnoh  ", region_version=4)
    assert s.region_name == "Sinnoh"
    assert s.region_version == 4


def test_region_schema_rejects_empty_name():
    with pytest.raises(ValueError, match="region_name cannot be empty"):
        RegionSchema(region_name="   ", region_version=1)


def test_pokemon_schema_gender_normalization():
    s = PokemonSchema(
        region_id=1,
        pokedex_regional_number=25,
        pokedex_national_number=25,
        pokemon_name="Pikachu",
        pokemon_gender="male",
        is_shiny=False,
        pokemon_url="https://example.com/pikachu",
    )
    assert s.pokemon_gender == "Male"


def test_pokemon_schema_rejects_invalid_gender():
    with pytest.raises(ValueError, match="pokemon_gender must be one of"):
        PokemonSchema(
            region_id=1,
            pokedex_regional_number=25,
            pokedex_national_number=25,
            pokemon_name="Pikachu",
            pokemon_gender="unknown",
            pokemon_url="https://example.com/pikachu",
        )


def test_pokemon_schema_rejects_non_urlish_url():
    with pytest.raises(ValueError, match="pokemon_url must look like a URL"):
        PokemonSchema(
            region_id=1,
            pokedex_regional_number=25,
            pokedex_national_number=25,
            pokemon_name="Pikachu",
            pokemon_gender="Male",
            pokemon_url="not-a-url",
        )


def test_spawn_condition_probability_range_enforced():
    with pytest.raises(ValueError):
        SpawnConditionSchema(
            region_id=1,
            pokemon_id=1,
            location_name="Route 201",
            location_type="Hautes herbes",
            period_of_day="day",
            location_url="https://example.com/route-201",
            spawn_probability=101,
            spawn_level="10-11",
        )


def test_spawn_condition_level_format_enforced():
    with pytest.raises(ValueError, match="spawn_level must look like"):
        SpawnConditionSchema(
            region_id=1,
            pokemon_id=1,
            location_name="Route 201",
            location_type="Hautes herbes",
            period_of_day="day",
            location_url="https://example.com/route-201",
            spawn_probability=10,
            spawn_level="lvl 10",
        )


def test_spawn_condition_special_conditions_require_notes():
    with pytest.raises(ValueError, match="additional_notes is required"):
        SpawnConditionSchema(
            region_id=1,
            pokemon_id=1,
            location_name="Route 201",
            location_type="Hautes herbes",
            period_of_day="night",
            location_url="https://example.com/route-201",
            spawn_probability=10,
            spawn_level="10-11",
            is_special_conditions=True,
        )


def test_spawn_condition_period_of_day_normalizes():
    s = SpawnConditionSchema(
        region_id=1,
        pokemon_id=1,
        location_name="Route 201",
        location_type="Hautes herbes",
        period_of_day=" Day ",
        location_url="https://example.com/route-201",
        spawn_probability=10,
        spawn_level="10-11",
    )
    assert s.period_of_day == "day"

    s2 = SpawnConditionSchema(
        region_id=1,
        pokemon_id=1,
        location_name="Route 201",
        location_type="Hautes herbes",
        period_of_day="m",
        location_url="https://example.com/route-201",
        spawn_probability=10,
        spawn_level="10-11",
    )
    assert s2.period_of_day == "M"
