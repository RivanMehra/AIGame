# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based AI-powered RPG built with Pygame. The game features a modular architecture designed to support dynamic AI-generated content while maintaining stable core mechanics. It includes both overworld exploration and turn-based combat modes, similar to classic JRPGs like Pokemon.

## Environment Setup

- Python version: 3.13 (specified in `.python-version`)
- Uses uv for dependency management
- Virtual environment is located in `.venv/`

## Common Commands

### Development Setup
```bash
# Install dependencies (uv should handle this automatically)
uv sync

# Activate virtual environment (if needed manually)
source .venv/bin/activate  # On Unix/macOS
# or
.venv\Scripts\activate     # On Windows

# Run the new modular game
python new_main.py

# Run the old combat prototype (legacy)
python main.py
```

### Dependencies
- pygame>=2.6.1 (primary game framework)

## Modular Architecture

The project follows a heavily modularized structure designed for AI content injection:

```
game/
├── core/                  # Core game systems
│   ├── game_state.py     # State management and mode transitions
│   └── config.py         # Game configuration and constants
├── modes/                 # Game mode implementations
│   ├── base_mode.py      # Abstract base for all modes
│   ├── combat_mode.py    # Turn-based combat interface
│   └── overworld_mode.py # 2D tile-based exploration
├── entities/              # Game entity definitions
│   ├── base_entity.py    # Base entity with HP/stats
│   ├── player.py         # Player with progression system
│   └── enemies.py        # Enemy types and AI behaviors
├── systems/               # Core game mechanics
│   └── combat_system.py  # Damage calculation and abilities
├── ui/                    # User interface components
│   └── combat_ui.py      # Combat interface rendering
└── content/               # AI content integration (future)
```

### State Management System
- `GameStateManager` handles transitions between different game modes
- Event-based communication between modes
- Persistent data storage for player state and world state
- Clean separation of mode-specific logic

### Game Modes

**Overworld Mode** (`game/modes/overworld_mode.py`):
- 2D tilemap navigation with WASD/arrow keys
- Tile-based collision detection
- Random encounter system in designated zones
- Camera system that follows the player
- Simple map generation (will be AI-powered later)

**Combat Mode** (`game/modes/combat_mode.py`):
- Turn-based combat with player and enemy phases
- Action menu system (Attack, Defend, Special abilities)
- Animation system with screen shake and damage numbers
- Combat log with message history
- Victory/defeat handling with experience gain

### Content Architecture (AI-Ready)

The architecture is designed to easily inject AI-generated content:

**Stable Systems** (never change):
- Core combat mechanics and damage calculation
- Movement and navigation systems
- UI frameworks and rendering
- Save/load functionality

**Dynamic Content Injection Points** (future AI integration):
- Enemy generation (`enemies.py` classes)
- Map/level generation (`overworld_mode.py` tilemap)
- Story and dialogue systems
- Ability and item generation
- Visual asset generation

## Game Controls

### Overworld Mode
- **WASD/Arrow Keys**: Move player character
- **SPACE**: Trigger test battle
- **ESC**: Quit game

### Combat Mode
- **UP/DOWN arrows**: Navigate action menu
- **SPACE/ENTER**: Execute selected action
- **ESC**: Quit game

## Game Flow

```
Overworld → [Encounter/Event] → Combat Mode → [Victory/Defeat] → Overworld
```

- Player explores 2D overworld with tile-based movement
- Step on encounter zones to trigger random battles
- Combat mode handles turn-based battles
- Return to overworld with experience/items gained

## Combat System

### Actions Available
- **Attack**: Standard damage (base power 1.0x)
- **Defend**: Reduces incoming damage by 50% next turn
- **Power Strike**: Special attack (1.5x power, costs 10 SP)

### Mechanics
- 10% critical hit chance with 2x damage
- ±10% damage variance for unpredictability
- Defense reduces damage by half its value
- Experience-based leveling system

## Development Notes

- Use `new_main.py` for the modular version, `main.py` is legacy
- Each mode is completely self-contained and communicates via events
- Player state persists across mode transitions
- All configuration values are centralized in `GameConfig`
- The system is designed for easy AI content integration without changing core mechanics
- Future AI integration points are clearly marked in the codebase