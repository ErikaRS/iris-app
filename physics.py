"""
Physics and collision detection system.
"""

import math
from typing import Protocol, Tuple


class Collidable(Protocol):
    """Protocol for objects that can participate in collision detection."""
    x: float
    y: float
    size: float


class PhysicsSystem:
    """Handles collision detection and physics calculations."""
    
    @staticmethod
    def check_collision(entity1: Collidable, entity2: Collidable) -> bool:
        """Check if two entities are colliding based on their circular bounds."""
        dx = entity1.x - entity2.x
        dy = entity1.y - entity2.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance < (entity1.size + entity2.size) / 2
    
    @staticmethod
    def get_distance(entity1: Collidable, entity2: Collidable) -> float:
        """Calculate distance between two entities."""
        dx = entity1.x - entity2.x
        dy = entity1.y - entity2.y
        return math.sqrt(dx * dx + dy * dy)
    
    @staticmethod
    def normalize_vector(x: float, y: float) -> Tuple[float, float]:
        """Normalize a 2D vector to unit length."""
        length = math.sqrt(x * x + y * y)
        if length > 0:
            return x / length, y / length
        return 0.0, 0.0
    
    @staticmethod
    def clamp_to_bounds(x: float, y: float, size: float, world_size: float) -> Tuple[float, float]:
        """Clamp entity position to world boundaries."""
        half_world = world_size / 2
        half_size = size / 2
        
        clamped_x = max(-half_world + half_size, min(half_world - half_size, x))
        clamped_y = max(-half_world + half_size, min(half_world - half_size, y))
        
        return clamped_x, clamped_y
