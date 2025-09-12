"""
Main game logic and state management.
"""

import pygame
from typing import List
from OpenGL.GL import *
from OpenGL.GLU import *

from config import *
from entities import Bunny, Carrot, Bee, Obstacle, Fox
from physics import PhysicsSystem
from world_generator import WorldGenerator
from ui import UIRenderer
from renderer import BaseRenderer


class Game:
    """Main game class that manages game state and coordinates all systems."""

    def __init__(self):
        self._initialize_pygame()
        self._initialize_opengl()
        self._initialize_game_state()
        self._initialize_world()

    def _initialize_pygame(self) -> None:
        """Set up pygame and the game window."""
        pygame.init()
        pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.OPENGL | pygame.DOUBLEBUF)
        pygame.display.set_caption("Chibi Bunny Adventure")
        self.clock = pygame.time.Clock()

    def _initialize_opengl(self) -> None:
        """Configure OpenGL settings."""
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(*BACKGROUND_COLOR, 1.0)

    def _initialize_game_state(self) -> None:
        """Initialize game state variables."""
        self.bunny = Bunny(0, 0)
        self.positive_score = 0
        self.lives = STARTING_LIVES
        self.level = 1
        self.game_over = False
        self.reset_button_visible = False

        # Initialize renderers
        self.ui_renderer = UIRenderer()
        self.base_renderer = BaseRenderer()

    def _get_counts_for_level(self) -> tuple[int, int, int, int]:
        """Compute entity counts scaled by current level.

        Returns: (obstacles, carrots, bees, foxes)
        """
        # Keep carrots fairly constant to preserve level pacing
        carrots = CARROT_COUNT
        # Scale difficulty primarily via bees and foxes; modest obstacle growth
        obstacles = min(int(OBSTACLE_COUNT + (self.level - 1) * 3), int(WORLD_SIZE * WORLD_SIZE))
        bees = min(BEE_COUNT + (self.level - 1) * 2, 60)
        foxes = min(FOX_COUNT + (self.level - 1), 30)
        return obstacles, carrots, bees, foxes

    def _initialize_world(self) -> None:
        """Generate the game world for the current level."""
        obstacle_count, carrot_count, bee_count, fox_count = self._get_counts_for_level()
        self.obstacles = WorldGenerator.generate_obstacles(obstacle_count)
        self.carrots = WorldGenerator.generate_carrots(self.obstacles, carrot_count)
        self.bees = WorldGenerator.generate_bees(self.obstacles, self.carrots, bee_count)
        self.foxes = WorldGenerator.generate_foxes(self.obstacles, self.carrots, self.bees, fox_count)

    def update(self, dt: float) -> None:
        """Update all game systems."""
        if self.game_over:
            return

        keys_pressed = pygame.key.get_pressed()
        old_x, old_y = self.bunny.x, self.bunny.y

        # Update entities
        self.bunny.update(dt, keys_pressed)
        for bee in self.bees:
            bee.update(dt)
        for fox in self.foxes:
            fox.update(dt)

        # Handle collisions
        self._handle_collisions(old_x, old_y)

        # Check level clear condition
        if len(self.carrots) == 0:
            self.advance_level()

    def _handle_collisions(self, old_x: float, old_y: float) -> None:
        """Handle all collision detection and responses."""
        # Obstacle collisions (block movement)
        for obstacle in self.obstacles:
            if PhysicsSystem.check_collision(self.bunny, obstacle):
                self.bunny.x = old_x
                self.bunny.y = old_y
                return

        # Fox collisions (damage and block movement)
        for fox in self.foxes:
            if PhysicsSystem.check_collision(self.bunny, fox):
                self.bunny.x = old_x
                self.bunny.y = old_y

                if not self.bunny.is_taking_damage():
                    self._damage_bunny()
                return

        # Carrot collisions (collect)
        for carrot in self.carrots[:]:  # Use slice to safely modify during iteration
            if PhysicsSystem.check_collision(self.bunny, carrot):
                self.carrots.remove(carrot)
                self.positive_score += CARROT_POINTS

        # Bee collisions (damage)
        for bee in self.bees:
            if PhysicsSystem.check_collision(self.bunny, bee):
                if not self.bunny.is_taking_damage():
                    self._damage_bunny()
                    self.positive_score = max(0, self.positive_score + BEE_PENALTY)

    def _damage_bunny(self) -> None:
        """Apply damage to the bunny."""
        self.bunny.take_damage()
        self.lives -= 1
        if self.lives <= 0:
            self.game_over = True
            self.reset_button_visible = True

    def advance_level(self) -> None:
        """Advance to the next level and regenerate the world with increased difficulty."""
        self.level += 1
        # Reset bunny position and state but keep score and lives
        self.bunny.x = 0
        self.bunny.y = 0
        self.bunny.damage_time = 0
        self.bunny.hop_time = 0
        # Regenerate world for new level
        self._initialize_world()

    def draw(self) -> None:
        """Render the entire game."""
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Set up world projection
        self._setup_world_projection()

        # Draw world
        self._draw_field()
        self._draw_entities()

        # Draw UI
        self.ui_renderer.setup_ui_projection()
        self._draw_ui()

        pygame.display.flip()

    def _setup_world_projection(self) -> None:
        """Set up OpenGL projection for world rendering."""
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()

        # Camera follows bunny
        camera_x = self.bunny.x
        camera_y = self.bunny.y
        view_size = 4.0

        glOrtho(camera_x - view_size, camera_x + view_size,
                camera_y - view_size, camera_y + view_size,
                -1, 1)

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

    def _draw_field(self) -> None:
        """Draw the grass field background."""
        tile_size = 1.0
        for x in range(int(-WORLD_SIZE/2), int(WORLD_SIZE/2)):
            for y in range(int(-WORLD_SIZE/2), int(WORLD_SIZE/2)):
                # Add slight color variation for grass
                variation = 0.1 * ((x + y) % 3 - 1)
                glColor3f(
                    GRASS_GREEN[0] + variation,
                    GRASS_GREEN[1] + variation,
                    GRASS_GREEN[2] + variation
                )
                self.base_renderer.draw_rect(x, y, tile_size, tile_size)

    def _draw_entities(self) -> None:
        """Draw all game entities."""
        for obstacle in self.obstacles:
            obstacle.draw()

        for fox in self.foxes:
            fox.draw()

        for carrot in self.carrots:
            carrot.draw()

        for bee in self.bees:
            bee.draw()

        self.bunny.draw()

    def _draw_ui(self) -> None:
        """Draw all UI elements."""
        self.ui_renderer.draw_game_ui(self.positive_score, self.lives, len(self.carrots), self.level)

        if self.reset_button_visible or self.game_over:
            self.ui_renderer.draw_reset_button()

        if self.game_over:
            self.ui_renderer.draw_game_over_screen()

    def handle_mouse_click(self, mouse_x: int, mouse_y: int) -> None:
        """Handle mouse click events."""
        if not (self.reset_button_visible or self.game_over):
            return

        # Convert pygame coordinates to OpenGL coordinates
        gl_mouse_y = WINDOW_HEIGHT - mouse_y
        button_bounds = self.ui_renderer.get_reset_button_bounds()

        if (button_bounds[0] <= mouse_x <= button_bounds[2] and 
            button_bounds[1] <= gl_mouse_y <= button_bounds[3]):
            self.reset_game()

    def reset_game(self) -> None:
        """Reset the game to initial state."""
        # Reset bunny
        self.bunny.x = 0
        self.bunny.y = 0
        self.bunny.damage_time = 0
        self.bunny.hop_time = 0

        # Reset game state
        self.positive_score = 0
        self.lives = STARTING_LIVES
        self.level = 1
        self.game_over = False
        self.reset_button_visible = False

        # Regenerate world
        self._initialize_world()

    def run(self) -> None:
        """Main game loop."""
        running = True

        while running:
            dt = self.clock.tick(FPS) / 1000.0

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        mouse_pos = pygame.mouse.get_pos()
                        self.handle_mouse_click(*mouse_pos)

            self.update(dt)
            self.draw()

        pygame.quit()
