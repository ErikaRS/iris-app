#!/usr/bin/env python3
"""
Chibi Bunny Adventure
A top-down 2D OpenGL game where a bunny collects carrots and avoids bees.
"""

from game import Game


def main() -> None:
    """Entry point for the Chibi Bunny Adventure game."""
    try:
        game = Game()
        game.run()
    except KeyboardInterrupt:
        print("Game interrupted by user")
    except Exception as e:
        print(f"Game error: {e}")
        raise


if __name__ == "__main__":
    main()
