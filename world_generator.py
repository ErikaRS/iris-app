"""
World generation system for creating game levels.
"""

import math
import random
from typing import List, TYPE_CHECKING

from config import *
from physics import PhysicsSystem

if TYPE_CHECKING:
    from entities import GameEntity, Obstacle, Carrot, Bee, Fox


class WorldGenerator:
    """Handles procedural generation of game world entities."""

    @staticmethod
    def generate_obstacles(count: int = OBSTACLE_COUNT) -> List['Obstacle']:
        """Generate tree obstacles in the world."""
        from entities import Obstacle

        obstacles: List[Obstacle] = []
        attempts = 0
        # Add an attempts guard to avoid infinite loops with high counts
        while len(obstacles) < count and attempts < MAX_SPAWN_ATTEMPTS * max(1, count // 5):
            x = random.uniform(-WORLD_SIZE / 2 + 1, WORLD_SIZE / 2 - 1)
            y = random.uniform(-WORLD_SIZE / 2 + 1, WORLD_SIZE / 2 - 1)

            # Don't spawn on bunny starting position
            if math.sqrt(x * x + y * y) > MIN_SPAWN_DISTANCE_FROM_BUNNY:
                candidate = Obstacle(x, y)
                # Avoid overlapping obstacles too closely
                if all(not PhysicsSystem.check_collision(candidate, o) for o in obstacles):
                    obstacles.append(candidate)
            attempts += 1

        return obstacles

    @staticmethod
    def generate_carrots(obstacles: List['Obstacle'], count: int = CARROT_COUNT) -> List['Carrot']:
        """Generate carrots avoiding obstacles and bunny."""
        from entities import Carrot

        carrots: List[Carrot] = []
        attempts = 0

        while len(carrots) < count and attempts < MAX_SPAWN_ATTEMPTS * max(1, count // 5):
            x = random.uniform(-WORLD_SIZE / 2 + 1, WORLD_SIZE / 2 - 1)
            y = random.uniform(-WORLD_SIZE / 2 + 1, WORLD_SIZE / 2 - 1)
            carrot = Carrot(x, y)

            if WorldGenerator._is_valid_spawn_position(carrot, obstacles, []):
                carrots.append(carrot)

            attempts += 1

        return carrots

    @staticmethod
    def generate_bees(obstacles: List['Obstacle'], carrots: List['Carrot'], count: int = BEE_COUNT) -> List['Bee']:
        """Generate bees avoiding obstacles, bunny, and carrots."""
        from entities import Bee

        bees: List[Bee] = []
        attempts = 0

        while len(bees) < count and attempts < MAX_SPAWN_ATTEMPTS * max(1, count // 5):
            x = random.uniform(-WORLD_SIZE / 2 + 1, WORLD_SIZE / 2 - 1)
            y = random.uniform(-WORLD_SIZE / 2 + 1, WORLD_SIZE / 2 - 1)
            bee = Bee(x, y)

            if WorldGenerator._is_valid_spawn_position(bee, obstacles, carrots):
                bees.append(bee)

            attempts += 1

        return bees

    @staticmethod
    def generate_foxes(
        obstacles: List['Obstacle'],
        carrots: List['Carrot'],
        bees: List['Bee'],
        count: int = FOX_COUNT,
    ) -> List['Fox']:
        """Generate foxes avoiding obstacles, bunny, carrots, and bees."""
        from entities import Fox

        foxes: List[Fox] = []
        attempts = 0

        while len(foxes) < count and attempts < MAX_SPAWN_ATTEMPTS * max(1, count // 5):
            x = random.uniform(-WORLD_SIZE / 2 + 1, WORLD_SIZE / 2 - 1)
            y = random.uniform(-WORLD_SIZE / 2 + 1, WORLD_SIZE / 2 - 1)
            fox = Fox(x, y)

            if WorldGenerator._is_valid_spawn_position(fox, obstacles, carrots + bees):
                foxes.append(fox)

            attempts += 1

        return foxes

    @staticmethod
    def _is_valid_spawn_position(
        entity: 'GameEntity', obstacles: List['GameEntity'], other_entities: List['GameEntity']
    ) -> bool:
        """Check if spawn position is valid (not too close to bunny or other entities)."""
        # Don't spawn too close to bunny starting position
        if math.sqrt(entity.x * entity.x + entity.y * entity.y) < MIN_SPAWN_DISTANCE_FROM_BUNNY:
            return False

        # Don't spawn on obstacles
        for obstacle in obstacles:
            if PhysicsSystem.check_collision(entity, obstacle):
                return False

        # Don't spawn on other entities
        for other in other_entities:
            if PhysicsSystem.check_collision(entity, other):
                return False

        return True
