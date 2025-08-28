# Chibi Bunny Adventure

A cute top-down 2D OpenGL game where you play as an adorable chibi bunny hopping through a field!

## Game Mechanics
- **Move:** WASD or arrow keys to hop around
- **Collect:** Golden carrots for +10 points each
- **Avoid:** Buzzing bees that cost -5 points and foxes that cost lives
- **Navigate:** Around trees and obstacles

## Setup

1. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the game:
```bash
python main.py
```

## Controls
- **WASD** or **Arrow Keys**: Move bunny
- **ESC**: Quit game
- **Mouse**: Click RESET button to restart

## Code Structure

The codebase is organized into clean, maintainable modules:

- `main.py` - Entry point and error handling
- `game.py` - Main game logic and state management
- `entities.py` - All game entity classes (Bunny, Carrot, Bee, Fox, Obstacle)
- `physics.py` - Collision detection and physics calculations
- `renderer.py` - Base rendering utilities and text rendering
- `ui.py` - User interface rendering
- `world_generator.py` - Procedural world generation
- `config.py` - All game constants and configuration

## Features
- Cute chibi art style with big heads and rounded shapes
- Smooth camera following the bunny
- Hopping and buzzing animations
- Collision detection with obstacles and enemies
- Score system with lives
- Randomly generated world
- Clean modular architecture with type hints

Enjoy hopping around the field! 🐰🥕
