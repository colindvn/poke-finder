# Data

## I. Data structure on website

On [Pokébip](https://pokebip.com), data about pokemons is available for every pokemon from national pokedex (with fewer information) as well as by place (routes, canal...). Therefore, there is one URL per place.

In each webpage, there are tables containing informations about pokemons you can find in every type of place (water, on the ground...) but also other unrequired information (enemies, objects...). These information are thus filtered to only keep pokemons.

*Note : some pages contain information about special pokemons (legendaries or not), these pokemons don't have the info we need, so we disregard them too.*

## II. Data structure on poke finder

### Design Rationale

Our version uses a three-table design to properly represent the relationship between pokemons and routes.
The three-table design separates concerns:
- **Regions**: Core information of a region
- **Pokemons**: Core information of a pokemon
- **SpawnConditions**: Indicates the conditions of a pokemon spawning on a specific route with specific probability.

### Table 1: `regions`

Core information of a region

#### Fields

| Field Name | Type | Constraints | Description |
|------------|------|-------------|-------------|
| `id` | Integer | PK, Auto-increment | Primary key |
| `region_name` | String | NOT NULL, Unique | Original region name (Sinnoh, Johto...) |
| `region_version` | Integer | NOT NULL | Region version (Johto: 1, Sinnoh: 4...) |

### Table 2: `pokemons`

Core information of a pokemon

#### Fields

| Field Name | Type | Constraints | Description |
|------------|------|-------------|-------------|
| `id` | Integer | PK, Auto-increment | Primary key |
| `region_id` | Integer | FK → regions.id, NOT NULL, Unique | Foreign key to regions table |
| `pokedex_regional_number` | Integer | NOT NULL | Pokedex Regional number |
| `pokedex_national_number` | Integer | NOT NULL | Pokedex National number |
| `pokemon_name` | String | NOT NULL | Pokemon name ("Pikachu"...) |
| `pokemon_gender` | String | NOT NULL | Pokemon gender ("Male", "Female", "None") |
| `is_shiny` | Boolean | NOT NULL, Default: False | Flag indicating if pokemon is shiny |
| `pokemon_url` | Text | NOT NULL | Link to the reference page |

### Table 3: `spawn_conditions`

Indicates the conditions of a pokemon spawning on a specific route with specific probability.

#### Fields

| Field Name | Type | Constraints | Description |
|------------|------|-------------|-------------|
| `id` | Integer | PK, Auto-increment | Primary key |
| `region_id` | Integer | FK → regions.id, NOT NULL, Unique | Foreign key to regions table |
| `pokemon_id` | Integer |FK → pokemons.id, NOT NULL, Unique| Foreign key to pokemons table |
| `location_name` | String | NOT NULL | Location name ("Route 201" ...) |
| `location_type` | String | NOT NULL | Type of location ("Hautes herbes", "Troupeaux", ...) |
| `period_of_day` | String | NOT NULL | Day period ("day", "night", ...) |
| `location_url` | Text | NOT NULL | Link to the reference page |
| `spawn_probability` | Integer | NOT NULL | Probability of pokemon spawning |
| `spawn_level` | String | NOT NULL | Level of pokemon spawning |
| `is_special_condition` | Boolean | NOT NULL, Default: False | Flag indicating if pokemon requires special conditions to spawn |
| `additional_notes` | String | | Notes on special conditions if necessary |
