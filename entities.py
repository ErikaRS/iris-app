"""
Game entity classes for the Chibi Bunny Adventure game.
"""

import math
import random
from typing import Dict, Tuple
import pygame
from OpenGL.GL import *

from config import *
from renderer import BaseRenderer
from physics import PhysicsSystem


class GameEntity:
    """Base class for all game entities."""
    
    def __init__(self, x: float, y: float, size: float):
        self.x = x
        self.y = y
        self.size = size
        self.renderer = BaseRenderer()
    
    def get_bounds(self) -> Tuple[float, float, float, float]:
        """Get entity bounding box (left, top, right, bottom)."""
        return (
            self.x - self.size / 2,
            self.y - self.size / 2,
            self.x + self.size / 2,
            self.y + self.size / 2
        )
    
    def draw(self) -> None:
        """Draw the entity. Override in subclasses."""
        pass


class Bunny(GameEntity):
    """The player-controlled bunny character."""
    
    def __init__(self, x: float, y: float):
        super().__init__(x, y, BUNNY_SIZE)
        self.speed = BUNNY_SPEED
        self.hop_time = 0.0
        self.damage_time = 0.0
    
    def update(self, dt: float, keys_pressed: Dict[int, bool]) -> None:
        """Update bunny position and animations."""
        # Calculate movement
        dx = dy = 0
        if keys_pressed[pygame.K_a] or keys_pressed[pygame.K_LEFT]:
            dx = -self.speed * dt
        if keys_pressed[pygame.K_d] or keys_pressed[pygame.K_RIGHT]:
            dx = self.speed * dt
        if keys_pressed[pygame.K_w] or keys_pressed[pygame.K_UP]:
            dy = self.speed * dt
        if keys_pressed[pygame.K_s] or keys_pressed[pygame.K_DOWN]:
            dy = -self.speed * dt
        
        # Apply movement
        self.x += dx
        self.y += dy
        
        # Keep bunny in world bounds
        self.x, self.y = PhysicsSystem.clamp_to_bounds(self.x, self.y, self.size, WORLD_SIZE)
        
        # Update animations
        if dx != 0 or dy != 0:
            self.hop_time += dt * HOP_SPEED_MULTIPLIER
        else:
            self.hop_time = 0
        
        if self.damage_time > 0:
            self.damage_time -= dt
    
    def take_damage(self) -> None:
        """Apply damage animation to bunny."""
        self.damage_time = DAMAGE_DURATION
    
    def is_taking_damage(self) -> bool:
        """Check if bunny is currently in damage state."""
        return self.damage_time > 0
    
    def draw(self) -> None:
        """Draw the cute chibi bunny."""
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        
        # Hopping animation
        hop_offset = abs(math.sin(self.hop_time)) * 0.05
        glTranslatef(0, 0, hop_offset)
        
        # Damage animation - blink effect
        if self.damage_time > 0 and int(self.damage_time * 10) % 2 == 0:
            glPopMatrix()
            return
        
        # Draw bunny parts
        self._draw_body()
        self._draw_head()
        self._draw_ears()
        self._draw_face()
        
        glPopMatrix()
    
    def _draw_body(self) -> None:
        """Draw bunny body."""
        glColor3f(*BUNNY_WHITE)
        self.renderer.draw_oval(0, -0.05, 0.15, 0.1)
    
    def _draw_head(self) -> None:
        """Draw bunny head."""
        glColor3f(*BUNNY_PINK)
        self.renderer.draw_circle(0, 0.08, 0.12)
    
    def _draw_ears(self) -> None:
        """Draw bunny ears."""
        # Outer ears
        glColor3f(*BUNNY_PINK)
        self.renderer.draw_oval(-0.06, 0.18, 0.03, 0.08)
        self.renderer.draw_oval(0.06, 0.18, 0.03, 0.08)
        
        # Inner ears
        glColor3f(*BUNNY_INNER_EAR)
        self.renderer.draw_oval(-0.06, 0.18, 0.015, 0.04)
        self.renderer.draw_oval(0.06, 0.18, 0.015, 0.04)
    
    def _draw_face(self) -> None:
        """Draw bunny face features."""
        # Eyes
        glColor3f(*FOX_BLACK)
        self.renderer.draw_circle(-0.04, 0.1, 0.02)
        self.renderer.draw_circle(0.04, 0.1, 0.02)
        
        # Nose
        glColor3f(*BUNNY_NOSE)
        self.renderer.draw_circle(0, 0.06, 0.008)


class Carrot(GameEntity):
    """Collectible carrot item."""
    
    def __init__(self, x: float, y: float):
        super().__init__(x, y, CARROT_SIZE)
    
    def draw(self) -> None:
        """Draw the carrot."""
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        
        # Carrot body
        glColor3f(*CARROT_ORANGE)
        self.renderer.draw_triangle(0, 0.1, -0.05, -0.05, 0.05, -0.05)
        
        # Carrot leaves
        glColor3f(*CARROT_GREEN)
        for i in range(3):
            angle = i * 2 * math.pi / 3
            leaf_x = 0.03 * math.cos(angle)
            leaf_y = 0.1 + 0.03 * math.sin(angle)
            self.renderer.draw_triangle(
                leaf_x, leaf_y,
                leaf_x - 0.01, leaf_y + 0.04,
                leaf_x + 0.01, leaf_y + 0.04
            )
        
        glPopMatrix()


class Bee(GameEntity):
    """Dangerous bee enemy."""
    
    def __init__(self, x: float, y: float):
        super().__init__(x, y, BEE_SIZE)
        self.buzz_time = random.random() * 2 * math.pi
    
    def update(self, dt: float) -> None:
        """Update bee buzzing animation."""
        self.buzz_time += dt * BUZZ_SPEED_MULTIPLIER
    
    def draw(self) -> None:
        """Draw the buzzing bee."""
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        
        # Buzzing animation
        buzz_offset = math.sin(self.buzz_time) * 0.02
        glTranslatef(buzz_offset, 0, abs(math.sin(self.buzz_time * 2)) * 0.03)
        
        # Bee body
        glColor3f(*BEE_YELLOW)
        self.renderer.draw_oval(0, 0, 0.06, 0.04)
        
        # Black stripes
        glColor3f(*BEE_BLACK)
        self.renderer.draw_oval(-0.02, 0, 0.01, 0.04)
        self.renderer.draw_oval(0.02, 0, 0.01, 0.04)
        
        # Wings
        glColor3f(*BEE_WING)
        self.renderer.draw_oval(-0.04, 0.02, 0.03, 0.02)
        self.renderer.draw_oval(0.04, 0.02, 0.03, 0.02)
        
        glPopMatrix()


class Obstacle(GameEntity):
    """Static tree obstacle."""
    
    def __init__(self, x: float, y: float):
        super().__init__(x, y, OBSTACLE_SIZE)
    
    def draw(self) -> None:
        """Draw the tree obstacle."""
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        
        # Tree trunk
        glColor3f(*TREE_BROWN)
        self.renderer.draw_rect(-0.03, -0.1, 0.06, 0.15)
        
        # Tree crown
        glColor3f(*TREE_GREEN)
        self.renderer.draw_circle(0, 0.1, 0.15)
        
        glPopMatrix()


class Fox(GameEntity):
    """Moving fox enemy."""
    
    def __init__(self, x: float, y: float):
        super().__init__(x, y, FOX_SIZE)
        self.speed = FOX_SPEED
        self.direction_x, self.direction_y = PhysicsSystem.normalize_vector(
            random.uniform(-1, 1), random.uniform(-1, 1)
        )
        self.steps_remaining = random.randint(3, 10)
    
    def update(self, dt: float) -> None:
        """Update fox movement and AI."""
        # Move in current direction
        self.x += self.direction_x * self.speed * dt
        self.y += self.direction_y * self.speed * dt
        
        # Bounce off world bounds
        if (self.x <= -WORLD_SIZE/2 + self.size/2 or 
            self.x >= WORLD_SIZE/2 - self.size/2):
            self.direction_x = -self.direction_x
        
        if (self.y <= -WORLD_SIZE/2 + self.size/2 or 
            self.y >= WORLD_SIZE/2 - self.size/2):
            self.direction_y = -self.direction_y
        
        # Keep fox in bounds
        self.x, self.y = PhysicsSystem.clamp_to_bounds(self.x, self.y, self.size, WORLD_SIZE)
        
        # Change direction periodically
        self.steps_remaining -= dt * 3
        if self.steps_remaining <= 0:
            self._choose_new_direction()
    
    def _choose_new_direction(self) -> None:
        """Choose a new random direction for the fox."""
        self.direction_x, self.direction_y = PhysicsSystem.normalize_vector(
            random.uniform(-1, 1), random.uniform(-1, 1)
        )
        self.steps_remaining = random.randint(3, 10)
    
    def draw(self) -> None:
        """Draw the cute fox."""
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        
        self._draw_body()
        self._draw_head()
        self._draw_ears()
        self._draw_face()
        self._draw_tail()
        
        glPopMatrix()
    
    def _draw_body(self) -> None:
        """Draw fox body."""
        glColor3f(*FOX_ORANGE)
        self.renderer.draw_oval(0, -0.02, 0.1, 0.06)
    
    def _draw_head(self) -> None:
        """Draw fox head."""
        glColor3f(*FOX_ORANGE)
        self.renderer.draw_circle(0, 0.06, 0.08)
    
    def _draw_ears(self) -> None:
        """Draw fox ears."""
        # Outer ears
        glColor3f(*FOX_ORANGE)
        self.renderer.draw_triangle(-0.04, 0.12, -0.06, 0.08, -0.02, 0.08)
        self.renderer.draw_triangle(0.04, 0.12, 0.02, 0.08, 0.06, 0.08)
        
        # Inner ears
        glColor3f(*FOX_WHITE)
        self.renderer.draw_triangle(-0.04, 0.11, -0.05, 0.09, -0.03, 0.09)
        self.renderer.draw_triangle(0.04, 0.11, 0.03, 0.09, 0.05, 0.09)
    
    def _draw_face(self) -> None:
        """Draw fox face features."""
        # Eyes
        glColor3f(*FOX_BLACK)
        self.renderer.draw_circle(-0.025, 0.07, 0.012)
        self.renderer.draw_circle(0.025, 0.07, 0.012)
        
        # Nose
        glColor3f(*FOX_BLACK)
        self.renderer.draw_circle(0, 0.05, 0.006)
    
    def _draw_tail(self) -> None:
        """Draw fox tail."""
        glColor3f(*FOX_ORANGE)
        self.renderer.draw_oval(-0.08, -0.04, 0.04, 0.03)
        glColor3f(*FOX_WHITE)
        self.renderer.draw_oval(-0.08, -0.04, 0.02, 0.015)
