#!/usr/bin/env python3
"""
Cute Chibi Bunny Game
A top-down 2D OpenGL game where a bunny collects carrots and avoids bees.
"""

import math
import random
import pygame
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np

# Game constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60

# Game world constants
WORLD_SIZE = 12.0
BUNNY_SIZE = 0.3
CARROT_SIZE = 0.2
BEE_SIZE = 0.15
OBSTACLE_SIZE = 0.4
FOX_SIZE = 0.25

# Colors (chibi-style bright colors)
GRASS_GREEN = (0.4, 0.8, 0.4)
BUNNY_PINK = (1.0, 0.8, 0.9)
BUNNY_WHITE = (0.95, 0.95, 0.95)
CARROT_ORANGE = (1.0, 0.5, 0.1)
CARROT_GREEN = (0.2, 0.8, 0.2)
BEE_YELLOW = (1.0, 0.9, 0.1)
BEE_BLACK = (0.1, 0.1, 0.1)
TREE_BROWN = (0.4, 0.2, 0.1)
TREE_GREEN = (0.2, 0.6, 0.2)
FOX_ORANGE = (1.0, 0.4, 0.0)
FOX_WHITE = (0.95, 0.95, 0.95)
FOX_BLACK = (0.1, 0.1, 0.1)

class GameEntity:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        
    def get_bounds(self):
        return (self.x - self.size/2, self.y - self.size/2, 
                self.x + self.size/2, self.y + self.size/2)

class Bunny(GameEntity):
    def __init__(self, x, y):
        super().__init__(x, y, BUNNY_SIZE)
        self.speed = 3.0
        self.hop_time = 0.0
        self.damage_time = 0.0
        
    def update(self, dt, keys_pressed):
        # Movement
        dx = dy = 0
        if keys_pressed[pygame.K_a] or keys_pressed[pygame.K_LEFT]:
            dx = -self.speed * dt
        if keys_pressed[pygame.K_d] or keys_pressed[pygame.K_RIGHT]:
            dx = self.speed * dt
        if keys_pressed[pygame.K_w] or keys_pressed[pygame.K_UP]:
            dy = self.speed * dt
        if keys_pressed[pygame.K_s] or keys_pressed[pygame.K_DOWN]:
            dy = -self.speed * dt
            
        self.x += dx
        self.y += dy
        
        # Keep bunny in world bounds
        self.x = max(-WORLD_SIZE/2 + self.size/2, min(WORLD_SIZE/2 - self.size/2, self.x))
        self.y = max(-WORLD_SIZE/2 + self.size/2, min(WORLD_SIZE/2 - self.size/2, self.y))
        
        # Update hop animation
        if dx != 0 or dy != 0:
            self.hop_time += dt * 8
        else:
            self.hop_time = 0
            
        # Update damage animation
        if self.damage_time > 0:
            self.damage_time -= dt
            
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        
        # Hopping animation
        hop_offset = abs(math.sin(self.hop_time)) * 0.05
        glTranslatef(0, 0, hop_offset)
        
        # Damage animation - blink effect
        if self.damage_time > 0 and int(self.damage_time * 10) % 2 == 0:
            glPopMatrix()
            return  # Skip drawing to create blink effect
        
        # Draw cute chibi bunny
        # Body (oval)
        glColor3f(*BUNNY_WHITE)
        self._draw_oval(0, -0.05, 0.15, 0.1)
        
        # Head (bigger circle for chibi proportions)
        glColor3f(*BUNNY_PINK)
        self._draw_circle(0, 0.08, 0.12)
        
        # Ears (long ovals)
        glColor3f(*BUNNY_PINK)
        self._draw_oval(-0.06, 0.18, 0.03, 0.08)
        self._draw_oval(0.06, 0.18, 0.03, 0.08)
        
        # Inner ears
        glColor3f(1.0, 0.7, 0.8)
        self._draw_oval(-0.06, 0.18, 0.015, 0.04)
        self._draw_oval(0.06, 0.18, 0.015, 0.04)
        
        # Eyes (big for chibi style)
        glColor3f(0, 0, 0)
        self._draw_circle(-0.04, 0.1, 0.02)
        self._draw_circle(0.04, 0.1, 0.02)
        
        # Nose
        glColor3f(1.0, 0.4, 0.7)
        self._draw_circle(0, 0.06, 0.008)
        
        glPopMatrix()
    
    def _draw_circle(self, x, y, radius):
        glBegin(GL_TRIANGLE_FAN)
        glVertex2f(x, y)
        for i in range(17):
            angle = i * 2 * math.pi / 16
            glVertex2f(x + radius * math.cos(angle), y + radius * math.sin(angle))
        glEnd()
        
    def _draw_oval(self, x, y, width, height):
        glBegin(GL_TRIANGLE_FAN)
        glVertex2f(x, y)
        for i in range(17):
            angle = i * 2 * math.pi / 16
            glVertex2f(x + width * math.cos(angle), y + height * math.sin(angle))
        glEnd()

class Carrot(GameEntity):
    def __init__(self, x, y):
        super().__init__(x, y, CARROT_SIZE)
        
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        
        # Carrot body (triangle)
        glColor3f(*CARROT_ORANGE)
        glBegin(GL_TRIANGLES)
        glVertex2f(0, 0.1)
        glVertex2f(-0.05, -0.05)
        glVertex2f(0.05, -0.05)
        glEnd()
        
        # Carrot top (green leaves)
        glColor3f(*CARROT_GREEN)
        for i in range(3):
            angle = i * 2 * math.pi / 3
            x = 0.03 * math.cos(angle)
            y = 0.1 + 0.03 * math.sin(angle)
            glBegin(GL_TRIANGLES)
            glVertex2f(x, y)
            glVertex2f(x - 0.01, y + 0.04)
            glVertex2f(x + 0.01, y + 0.04)
            glEnd()
        
        glPopMatrix()

class Bee(GameEntity):
    def __init__(self, x, y):
        super().__init__(x, y, BEE_SIZE)
        self.buzz_time = random.random() * 2 * math.pi
        
    def update(self, dt):
        self.buzz_time += dt * 4
        
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        
        # Buzzing animation
        buzz_offset = math.sin(self.buzz_time) * 0.02
        glTranslatef(buzz_offset, 0, abs(math.sin(self.buzz_time * 2)) * 0.03)
        
        # Bee body (oval)
        glColor3f(*BEE_YELLOW)
        self._draw_oval(0, 0, 0.06, 0.04)
        
        # Black stripes
        glColor3f(*BEE_BLACK)
        self._draw_oval(-0.02, 0, 0.01, 0.04)
        self._draw_oval(0.02, 0, 0.01, 0.04)
        
        # Wings (transparent-ish)
        glColor3f(0.9, 0.9, 1.0)
        self._draw_oval(-0.04, 0.02, 0.03, 0.02)
        self._draw_oval(0.04, 0.02, 0.03, 0.02)
        
        glPopMatrix()
        
    def _draw_oval(self, x, y, width, height):
        glBegin(GL_TRIANGLE_FAN)
        glVertex2f(x, y)
        for i in range(17):
            angle = i * 2 * math.pi / 16
            glVertex2f(x + width * math.cos(angle), y + height * math.sin(angle))
        glEnd()

class Obstacle(GameEntity):
    def __init__(self, x, y):
        super().__init__(x, y, OBSTACLE_SIZE)
        
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        
        # Tree trunk
        glColor3f(*TREE_BROWN)
        glBegin(GL_QUADS)
        glVertex2f(-0.03, -0.1)
        glVertex2f(0.03, -0.1)
        glVertex2f(0.03, 0.05)
        glVertex2f(-0.03, 0.05)
        glEnd()
        
        # Tree crown (circle)
        glColor3f(*TREE_GREEN)
        self._draw_circle(0, 0.1, 0.15)
        
        glPopMatrix()
        
    def _draw_circle(self, x, y, radius):
        glBegin(GL_TRIANGLE_FAN)
        glVertex2f(x, y)
        for i in range(17):
            angle = i * 2 * math.pi / 16
            glVertex2f(x + radius * math.cos(angle), y + radius * math.sin(angle))
        glEnd()

class Fox(GameEntity):
    def __init__(self, x, y):
        super().__init__(x, y, FOX_SIZE)
        self.speed = 1.5
        self.direction_x = random.uniform(-1, 1)
        self.direction_y = random.uniform(-1, 1)
        # Normalize direction
        length = math.sqrt(self.direction_x**2 + self.direction_y**2)
        if length > 0:
            self.direction_x /= length
            self.direction_y /= length
        self.steps_remaining = random.randint(3, 10)
        
    def update(self, dt):
        # Move in current direction
        self.x += self.direction_x * self.speed * dt
        self.y += self.direction_y * self.speed * dt
        
        # Keep fox in world bounds
        if self.x <= -WORLD_SIZE/2 + self.size/2 or self.x >= WORLD_SIZE/2 - self.size/2:
            self.direction_x = -self.direction_x
        if self.y <= -WORLD_SIZE/2 + self.size/2 or self.y >= WORLD_SIZE/2 - self.size/2:
            self.direction_y = -self.direction_y
            
        self.x = max(-WORLD_SIZE/2 + self.size/2, min(WORLD_SIZE/2 - self.size/2, self.x))
        self.y = max(-WORLD_SIZE/2 + self.size/2, min(WORLD_SIZE/2 - self.size/2, self.y))
        
        # Change direction after certain number of steps
        self.steps_remaining -= dt * 3  # About 3 steps per second
        if self.steps_remaining <= 0:
            self.direction_x = random.uniform(-1, 1)
            self.direction_y = random.uniform(-1, 1)
            # Normalize direction
            length = math.sqrt(self.direction_x**2 + self.direction_y**2)
            if length > 0:
                self.direction_x /= length
                self.direction_y /= length
            self.steps_remaining = random.randint(3, 10)
    
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        
        # Fox body (oval)
        glColor3f(*FOX_ORANGE)
        self._draw_oval(0, -0.02, 0.1, 0.06)
        
        # Fox head (circle, chibi-style big head)
        glColor3f(*FOX_ORANGE)
        self._draw_circle(0, 0.06, 0.08)
        
        # Fox ears (triangular)
        glColor3f(*FOX_ORANGE)
        glBegin(GL_TRIANGLES)
        # Left ear
        glVertex2f(-0.04, 0.12)
        glVertex2f(-0.06, 0.08)
        glVertex2f(-0.02, 0.08)
        # Right ear
        glVertex2f(0.04, 0.12)
        glVertex2f(0.02, 0.08)
        glVertex2f(0.06, 0.08)
        glEnd()
        
        # Inner ears
        glColor3f(*FOX_WHITE)
        glBegin(GL_TRIANGLES)
        # Left inner ear
        glVertex2f(-0.04, 0.11)
        glVertex2f(-0.05, 0.09)
        glVertex2f(-0.03, 0.09)
        # Right inner ear
        glVertex2f(0.04, 0.11)
        glVertex2f(0.03, 0.09)
        glVertex2f(0.05, 0.09)
        glEnd()
        
        # Eyes
        glColor3f(*FOX_BLACK)
        self._draw_circle(-0.025, 0.07, 0.012)
        self._draw_circle(0.025, 0.07, 0.012)
        
        # Nose
        glColor3f(*FOX_BLACK)
        self._draw_circle(0, 0.05, 0.006)
        
        # Tail (fluffy oval behind)
        glColor3f(*FOX_ORANGE)
        self._draw_oval(-0.08, -0.04, 0.04, 0.03)
        glColor3f(*FOX_WHITE)
        self._draw_oval(-0.08, -0.04, 0.02, 0.015)
        
        glPopMatrix()
    
    def _draw_circle(self, x, y, radius):
        glBegin(GL_TRIANGLE_FAN)
        glVertex2f(x, y)
        for i in range(17):
            angle = i * 2 * math.pi / 16
            glVertex2f(x + radius * math.cos(angle), y + radius * math.sin(angle))
        glEnd()
        
    def _draw_oval(self, x, y, width, height):
        glBegin(GL_TRIANGLE_FAN)
        glVertex2f(x, y)
        for i in range(17):
            angle = i * 2 * math.pi / 16
            glVertex2f(x + width * math.cos(angle), y + height * math.sin(angle))
        glEnd()

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.OPENGL | pygame.DOUBLEBUF)
        pygame.display.set_caption("Chibi Bunny Adventure")
        
        # OpenGL setup
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(0.5, 0.8, 0.5, 1.0)  # Light green background
        
        # Game state
        self.bunny = Bunny(0, 0)
        self.carrots = []
        self.bees = []
        self.obstacles = []
        self.foxes = []
        self.positive_score = 0
        self.lives = 5
        self.game_over = False
        self.clock = pygame.time.Clock()
        self.reset_button_visible = False
        
        # Generate world
        self._generate_world()
        
    def _generate_world(self):
        # Clear existing entities (for reset)
        self.obstacles = []
        self.carrots = []
        self.bees = []
        self.foxes = []
        
        # Generate obstacles first
        for _ in range(25):
            x = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            y = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            # Make sure obstacles don't spawn on bunny
            if math.sqrt(x*x + y*y) > 1.0:
                self.obstacles.append(Obstacle(x, y))
        
        # Generate carrots (avoid obstacles and bunny)
        carrot_attempts = 0
        while len(self.carrots) < 25 and carrot_attempts < 100:
            x = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            y = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            carrot = Carrot(x, y)
            
            # Check if position is clear
            valid_position = True
            # Don't spawn on bunny
            if math.sqrt(x*x + y*y) < 1.0:
                valid_position = False
            # Don't spawn on obstacles
            for obstacle in self.obstacles:
                if self._check_collision(carrot, obstacle):
                    valid_position = False
                    break
            
            if valid_position:
                self.carrots.append(carrot)
            carrot_attempts += 1
            
        # Generate bees (avoid obstacles, bunny, and carrots)
        bee_attempts = 0
        while len(self.bees) < 12 and bee_attempts < 100:
            x = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            y = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            bee = Bee(x, y)
            
            # Check if position is clear
            valid_position = True
            # Don't spawn on bunny
            if math.sqrt(x*x + y*y) < 1.0:
                valid_position = False
            # Don't spawn on obstacles
            for obstacle in self.obstacles:
                if self._check_collision(bee, obstacle):
                    valid_position = False
                    break
            # Don't spawn on carrots
            for carrot in self.carrots:
                if self._check_collision(bee, carrot):
                    valid_position = False
                    break
            
            if valid_position:
                self.bees.append(bee)
            bee_attempts += 1
            
        # Generate foxes (avoid obstacles, bunny, carrots, and bees)
        fox_attempts = 0
        while len(self.foxes) < 6 and fox_attempts < 100:
            x = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            y = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            fox = Fox(x, y)
            
            # Check if position is clear
            valid_position = True
            # Don't spawn on bunny
            if math.sqrt(x*x + y*y) < 1.0:
                valid_position = False
            # Don't spawn on obstacles
            for obstacle in self.obstacles:
                if self._check_collision(fox, obstacle):
                    valid_position = False
                    break
            # Don't spawn on carrots
            for carrot in self.carrots:
                if self._check_collision(fox, carrot):
                    valid_position = False
                    break
            # Don't spawn on bees
            for bee in self.bees:
                if self._check_collision(fox, bee):
                    valid_position = False
                    break
            
            if valid_position:
                self.foxes.append(fox)
            fox_attempts += 1
    
    def _check_collision(self, entity1, entity2):
        dx = entity1.x - entity2.x
        dy = entity1.y - entity2.y
        distance = math.sqrt(dx*dx + dy*dy)
        return distance < (entity1.size + entity2.size) / 2
        
    def _handle_obstacle_collision(self, old_x, old_y):
        for obstacle in self.obstacles:
            if self._check_collision(self.bunny, obstacle):
                self.bunny.x = old_x
                self.bunny.y = old_y
                return
        for fox in self.foxes:
            if self._check_collision(self.bunny, fox):
                self.bunny.x = old_x
                self.bunny.y = old_y
                # Only cause damage if not already in damage state (prevent rapid damage)
                if self.bunny.damage_time <= 0:
                    self.lives -= 1
                    self.bunny.damage_time = 0.5
                    if self.lives <= 0:
                        self.game_over = True
                return
    
    def update(self, dt):
        keys_pressed = pygame.key.get_pressed()
        
        # Store old position for collision rollback
        old_x, old_y = self.bunny.x, self.bunny.y
        
        # Update bunny
        self.bunny.update(dt, keys_pressed)
        
        # Check obstacle collision
        self._handle_obstacle_collision(old_x, old_y)
        
        # Update bees
        for bee in self.bees:
            bee.update(dt)
            
        # Update foxes
        for fox in self.foxes:
            fox.update(dt)
            
        # Check carrot collection
        for carrot in self.carrots[:]:
            if self._check_collision(self.bunny, carrot):
                self.carrots.remove(carrot)
                self.positive_score += 1
                
        # Show reset button if all carrots collected
        self.reset_button_visible = len(self.carrots) == 0
                
        # Check bee collision
        for bee in self.bees:
            if self._check_collision(self.bunny, bee):
                # Only cause damage if not already in damage state (prevent rapid damage)
                if self.bunny.damage_time <= 0:
                    self.lives -= 1
                    self.bunny.damage_time = 0.5  # Start damage animation
                    if self.lives <= 0:
                        self.game_over = True
                # Move bee away to avoid multiple hits
                bee.x += random.uniform(-1, 1) * 0.5
                bee.y += random.uniform(-1, 1) * 0.5
                
        # Check fox collision (this handles foxes running into bunny)
        for fox in self.foxes:
            if self._check_collision(self.bunny, fox):
                # Only cause damage if not already in damage state (prevent rapid damage)
                if self.bunny.damage_time <= 0:
                    self.lives -= 1
                    self.bunny.damage_time = 0.5  # Start damage animation
                    if self.lives <= 0:
                        self.game_over = True
                # Move fox away to avoid multiple collisions
                fox.x += random.uniform(-1, 1) * 0.5
                fox.y += random.uniform(-1, 1) * 0.5
                
    def draw(self):
        glClear(GL_COLOR_BUFFER_BIT)
        
        # Set up 2D projection centered on bunny
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        view_size = 3.0
        gluOrtho2D(self.bunny.x - view_size, self.bunny.x + view_size,
                   self.bunny.y - view_size, self.bunny.y + view_size)
        
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        
        # Draw field background
        self._draw_field()
        
        # Draw game entities
        for obstacle in self.obstacles:
            obstacle.draw()
            
        for fox in self.foxes:
            fox.draw()
            
        for carrot in self.carrots:
            carrot.draw()
            
        for bee in self.bees:
            bee.draw()
            
        self.bunny.draw()
        
        # Draw UI
        self._draw_ui()
        
        pygame.display.flip()
        
    def _draw_field(self):
        # Draw grass tiles
        glColor3f(*GRASS_GREEN)
        tile_size = 1.0
        for x in range(int(-WORLD_SIZE/2), int(WORLD_SIZE/2)):
            for y in range(int(-WORLD_SIZE/2), int(WORLD_SIZE/2)):
                # Add slight color variation for grass
                variation = 0.1 * ((x + y) % 3 - 1)
                glColor3f(GRASS_GREEN[0] + variation, 
                         GRASS_GREEN[1] + variation, 
                         GRASS_GREEN[2] + variation)
                glBegin(GL_QUADS)
                glVertex2f(x, y)
                glVertex2f(x + tile_size, y)
                glVertex2f(x + tile_size, y + tile_size)
                glVertex2f(x, y + tile_size)
                glEnd()
    
    def _draw_ui(self):
        # Switch to screen coordinates for UI
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
        
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        
        # Draw UI background
        glColor3f(0.1, 0.1, 0.1)
        glBegin(GL_QUADS)
        glVertex2f(10, WINDOW_HEIGHT - 90)
        glVertex2f(350, WINDOW_HEIGHT - 90)
        glVertex2f(350, WINDOW_HEIGHT - 10)
        glVertex2f(10, WINDOW_HEIGHT - 10)
        glEnd()
        
        # Draw carrot icon and positive score
        self._draw_ui_carrot(25, WINDOW_HEIGHT - 30)
        glColor3f(1.0, 1.0, 1.0)
        self._draw_text(50, WINDOW_HEIGHT - 35, f"x{self.positive_score}")
        
        # Draw heart icon and lives
        self._draw_ui_heart(120, WINDOW_HEIGHT - 30)
        glColor3f(1.0, 1.0, 1.0)
        self._draw_text(145, WINDOW_HEIGHT - 35, f"x{self.lives}")
        
        # Draw carrots left with icon
        self._draw_ui_carrot(25, WINDOW_HEIGHT - 65)
        glColor3f(1.0, 1.0, 1.0)
        carrots_left = len(self.carrots)
        self._draw_text(50, WINDOW_HEIGHT - 70, f"Left: {carrots_left}")
        
        # Draw reset button if all carrots collected or game over
        if self.reset_button_visible or self.game_over:
            self._draw_reset_button()
            
        # Draw game over message
        if self.game_over:
            self._draw_game_over()
        
    def _draw_ui_carrot(self, x, y):
        glPushMatrix()
        glTranslatef(x, y, 0)
        glScalef(0.5, 0.5, 1.0)  # Make UI carrots smaller
        
        # Carrot body
        glColor3f(*CARROT_ORANGE)
        glBegin(GL_TRIANGLES)
        glVertex2f(0, 8)
        glVertex2f(-4, -4)
        glVertex2f(4, -4)
        glEnd()
        
        # Carrot top
        glColor3f(*CARROT_GREEN)
        for i in range(3):
            angle = i * 2 * math.pi / 3
            x_offset = 2 * math.cos(angle)
            y_offset = 8 + 2 * math.sin(angle)
            glBegin(GL_TRIANGLES)
            glVertex2f(x_offset, y_offset)
            glVertex2f(x_offset - 1, y_offset + 3)
            glVertex2f(x_offset + 1, y_offset + 3)
            glEnd()
        
        glPopMatrix()
        
    def _draw_ui_bee(self, x, y):
        glPushMatrix()
        glTranslatef(x, y, 0)
        glScalef(0.6, 0.6, 1.0)  # Make UI bees smaller
        
        # Bee body
        glColor3f(*BEE_YELLOW)
        self._draw_ui_oval(0, 0, 5, 3)
        
        # Black stripes
        glColor3f(*BEE_BLACK)
        self._draw_ui_oval(-2, 0, 1, 3)
        glColor3f(*BEE_BLACK)
        self._draw_ui_oval(2, 0, 1, 3)
        
        # Wings
        glColor3f(0.9, 0.9, 1.0)
        self._draw_ui_oval(-3, 2, 2, 1)
        self._draw_ui_oval(3, 2, 2, 1)
        
        glPopMatrix()
    
    def _draw_ui_heart(self, x, y):
        glPushMatrix()
        glTranslatef(x, y, 0)
        glScalef(0.8, 0.8, 1.0)
        
        # Draw heart shape using two circles and a triangle
        glColor3f(1.0, 0.2, 0.3)  # Red heart
        
        # Left circle of heart
        self._draw_ui_circle(-2, 2, 3)
        # Right circle of heart  
        self._draw_ui_circle(2, 2, 3)
        # Bottom triangle of heart
        glBegin(GL_TRIANGLES)
        glVertex2f(-4, 0)
        glVertex2f(4, 0)
        glVertex2f(0, -5)
        glEnd()
        
        glPopMatrix()
    
    def _draw_ui_circle(self, x, y, radius):
        glBegin(GL_TRIANGLE_FAN)
        glVertex2f(x, y)
        for i in range(17):
            angle = i * 2 * math.pi / 16
            glVertex2f(x + radius * math.cos(angle), y + radius * math.sin(angle))
        glEnd()
        
    def _draw_ui_oval(self, x, y, width, height):
        glBegin(GL_TRIANGLE_FAN)
        glVertex2f(x, y)
        for i in range(17):
            angle = i * 2 * math.pi / 16
            glVertex2f(x + width * math.cos(angle), y + height * math.sin(angle))
        glEnd()
        
    def _draw_text(self, x, y, text):
        # Draw text using simple bitmap-style characters
        char_width = 8
        char_height = 12
        
        for i, char in enumerate(text):
            char_x = x + i * char_width
            
            if char.isdigit():
                self._draw_digit(char_x, y, int(char))
            elif char == 'x':
                self._draw_x_char(char_x, y)
            elif char == ':':
                self._draw_colon(char_x, y)
            elif char == ' ':
                continue  # Just skip spaces
            elif char.upper() == 'L':
                self._draw_l_char(char_x, y)
            elif char.upper() == 'E':
                self._draw_e_char(char_x, y)
            elif char.upper() == 'F':
                self._draw_f_char(char_x, y)
            elif char.upper() == 'T':
                self._draw_t_char(char_x, y)
            elif char.upper() == 'R':
                self._draw_r_char(char_x, y)
            elif char.upper() == 'S':
                self._draw_s_char(char_x, y)
            elif char.upper() == 'G':
                self._draw_g_char(char_x, y)
            elif char.upper() == 'A':
                self._draw_a_char(char_x, y)
            elif char.upper() == 'M':
                self._draw_m_char(char_x, y)
            elif char.upper() == 'O':
                self._draw_o_char(char_x, y)
            elif char.upper() == 'V':
                self._draw_v_char(char_x, y)
            elif char.upper() == 'C':
                self._draw_c_char(char_x, y)
            elif char.upper() == 'I':
                self._draw_i_char(char_x, y)
            elif char.upper() == 'K':
                self._draw_k_char(char_x, y)
            elif char.upper() == 'P':
                self._draw_p_char(char_x, y)
            elif char.upper() == 'Y':
                self._draw_y_char(char_x, y)
            elif char.upper() == 'N':
                self._draw_n_char(char_x, y)
            elif char.upper() == 'H':
                self._draw_h_char(char_x, y)
                
    def _draw_digit(self, x, y, digit):
        # Improved digit rendering with thicker lines
        if digit == 0:
            self._draw_char_rect(x + 1, y + 1, 6, 2)     # top
            self._draw_char_rect(x + 1, y + 9, 6, 2)     # bottom
            self._draw_char_rect(x + 1, y + 1, 2, 10)    # left
            self._draw_char_rect(x + 5, y + 1, 2, 10)    # right
        elif digit == 1:
            self._draw_char_rect(x + 3, y + 1, 2, 10)    # vertical line
        elif digit == 2:
            self._draw_char_rect(x + 1, y + 9, 6, 2)     # top
            self._draw_char_rect(x + 1, y + 5, 6, 2)     # middle
            self._draw_char_rect(x + 1, y + 1, 6, 2)     # bottom
            self._draw_char_rect(x + 5, y + 7, 2, 4)     # top right
            self._draw_char_rect(x + 1, y + 1, 2, 4)     # bottom left
        elif digit == 3:
            self._draw_char_rect(x + 1, y + 9, 6, 2)     # top
            self._draw_char_rect(x + 1, y + 5, 6, 2)     # middle
            self._draw_char_rect(x + 1, y + 1, 6, 2)     # bottom
            self._draw_char_rect(x + 5, y + 1, 2, 10)    # right
        elif digit == 4:
            self._draw_char_rect(x + 1, y + 5, 6, 2)     # middle
            self._draw_char_rect(x + 1, y + 5, 2, 6)     # top left
            self._draw_char_rect(x + 5, y + 1, 2, 10)    # right
        elif digit == 5:
            self._draw_char_rect(x + 1, y + 9, 6, 2)     # top
            self._draw_char_rect(x + 1, y + 5, 6, 2)     # middle
            self._draw_char_rect(x + 1, y + 1, 6, 2)     # bottom
            self._draw_char_rect(x + 1, y + 5, 2, 6)     # top left
            self._draw_char_rect(x + 5, y + 1, 2, 4)     # bottom right
        elif digit == 6:
            self._draw_char_rect(x + 1, y + 9, 6, 2)     # top
            self._draw_char_rect(x + 1, y + 5, 6, 2)     # middle
            self._draw_char_rect(x + 1, y + 1, 6, 2)     # bottom
            self._draw_char_rect(x + 1, y + 1, 2, 10)    # left
            self._draw_char_rect(x + 5, y + 1, 2, 4)     # bottom right
        elif digit == 7:
            self._draw_char_rect(x + 1, y + 9, 6, 2)     # top
            self._draw_char_rect(x + 5, y + 1, 2, 10)    # right
        elif digit == 8:
            self._draw_char_rect(x + 1, y + 9, 6, 2)     # top
            self._draw_char_rect(x + 1, y + 5, 6, 2)     # middle
            self._draw_char_rect(x + 1, y + 1, 6, 2)     # bottom
            self._draw_char_rect(x + 1, y + 1, 2, 10)    # left
            self._draw_char_rect(x + 5, y + 1, 2, 10)    # right
        elif digit == 9:
            self._draw_char_rect(x + 1, y + 9, 6, 2)     # top
            self._draw_char_rect(x + 1, y + 5, 6, 2)     # middle
            self._draw_char_rect(x + 1, y + 1, 6, 2)     # bottom
            self._draw_char_rect(x + 1, y + 5, 2, 6)     # top left
            self._draw_char_rect(x + 5, y + 1, 2, 10)    # right
            
    def _draw_x_char(self, x, y):
        # Draw an 'x' character
        self._draw_char_rect(x + 1, y + 1, 2, 3)    # bottom left
        self._draw_char_rect(x + 5, y + 1, 2, 3)    # bottom right
        self._draw_char_rect(x + 3, y + 4, 2, 3)    # center
        self._draw_char_rect(x + 1, y + 8, 2, 3)    # top left
        self._draw_char_rect(x + 5, y + 8, 2, 3)    # top right
        
    def _draw_colon(self, x, y):
        # Draw a ':' character
        self._draw_char_rect(x + 3, y + 3, 2, 2)    # bottom dot
        self._draw_char_rect(x + 3, y + 7, 2, 2)    # top dot
        
    def _draw_l_char(self, x, y):
        # Draw an 'L' character
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # vertical
        self._draw_char_rect(x + 1, y + 1, 6, 2)    # bottom horizontal
        
    def _draw_e_char(self, x, y):
        # Draw an 'E' character
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # vertical
        self._draw_char_rect(x + 1, y + 1, 6, 2)    # bottom
        self._draw_char_rect(x + 1, y + 5, 5, 2)    # middle
        self._draw_char_rect(x + 1, y + 9, 6, 2)    # top
        
    def _draw_f_char(self, x, y):
        # Draw an 'F' character
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # vertical
        self._draw_char_rect(x + 1, y + 5, 5, 2)    # middle
        self._draw_char_rect(x + 1, y + 9, 6, 2)    # top
        
    def _draw_t_char(self, x, y):
        # Draw a 'T' character
        self._draw_char_rect(x + 1, y + 9, 6, 2)    # top horizontal
        self._draw_char_rect(x + 3, y + 1, 2, 10)   # vertical
    
    def _draw_r_char(self, x, y):
        # Draw an 'R' character
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # vertical
        self._draw_char_rect(x + 1, y + 9, 5, 2)    # top
        self._draw_char_rect(x + 1, y + 5, 5, 2)    # middle
        self._draw_char_rect(x + 5, y + 7, 2, 4)    # top right
        self._draw_char_rect(x + 4, y + 1, 3, 4)    # bottom right diagonal
    
    def _draw_s_char(self, x, y):
        # Draw an 'S' character
        self._draw_char_rect(x + 1, y + 9, 6, 2)    # top
        self._draw_char_rect(x + 1, y + 5, 6, 2)    # middle
        self._draw_char_rect(x + 1, y + 1, 6, 2)    # bottom
        self._draw_char_rect(x + 1, y + 7, 2, 4)    # top left
        self._draw_char_rect(x + 5, y + 1, 2, 4)    # bottom right
         
    def _draw_g_char(self, x, y):
        self._draw_char_rect(x + 1, y + 9, 6, 2)    # top
        self._draw_char_rect(x + 1, y + 1, 6, 2)    # bottom
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # left
        self._draw_char_rect(x + 5, y + 1, 2, 4)    # bottom right
        self._draw_char_rect(x + 3, y + 5, 4, 2)    # middle horizontal
        
    def _draw_a_char(self, x, y):
        self._draw_char_rect(x + 1, y + 9, 6, 2)    # top
        self._draw_char_rect(x + 1, y + 5, 6, 2)    # middle
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # left
        self._draw_char_rect(x + 5, y + 1, 2, 10)   # right
        
    def _draw_m_char(self, x, y):
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # left
        self._draw_char_rect(x + 5, y + 1, 2, 10)   # right
        self._draw_char_rect(x + 3, y + 7, 2, 4)    # middle top
        
    def _draw_o_char(self, x, y):
        self._draw_char_rect(x + 1, y + 9, 6, 2)    # top
        self._draw_char_rect(x + 1, y + 1, 6, 2)    # bottom
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # left
        self._draw_char_rect(x + 5, y + 1, 2, 10)   # right
        
    def _draw_v_char(self, x, y):
        self._draw_char_rect(x + 1, y + 7, 2, 4)    # top left
        self._draw_char_rect(x + 5, y + 7, 2, 4)    # top right
        self._draw_char_rect(x + 2, y + 3, 2, 4)    # middle left
        self._draw_char_rect(x + 4, y + 3, 2, 4)    # middle right
        self._draw_char_rect(x + 3, y + 1, 2, 2)    # bottom center
        
    def _draw_c_char(self, x, y):
        self._draw_char_rect(x + 1, y + 9, 6, 2)    # top
        self._draw_char_rect(x + 1, y + 1, 6, 2)    # bottom
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # left
        
    def _draw_i_char(self, x, y):
        self._draw_char_rect(x + 3, y + 1, 2, 10)   # vertical line
        
    def _draw_k_char(self, x, y):
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # vertical
        self._draw_char_rect(x + 3, y + 5, 4, 2)    # middle
        self._draw_char_rect(x + 3, y + 7, 2, 2)    # top middle
        self._draw_char_rect(x + 5, y + 9, 2, 2)    # top right
        self._draw_char_rect(x + 5, y + 1, 2, 2)    # bottom right
        
    def _draw_p_char(self, x, y):
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # vertical
        self._draw_char_rect(x + 1, y + 9, 5, 2)    # top
        self._draw_char_rect(x + 1, y + 5, 5, 2)    # middle
        self._draw_char_rect(x + 5, y + 7, 2, 4)    # top right
        
    def _draw_y_char(self, x, y):
        self._draw_char_rect(x + 1, y + 7, 2, 4)    # top left
        self._draw_char_rect(x + 5, y + 7, 2, 4)    # top right
        self._draw_char_rect(x + 3, y + 1, 2, 6)    # bottom center
        
    def _draw_n_char(self, x, y):
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # left
        self._draw_char_rect(x + 5, y + 1, 2, 10)   # right
        self._draw_char_rect(x + 3, y + 7, 2, 4)    # top middle
        
    def _draw_h_char(self, x, y):
        self._draw_char_rect(x + 1, y + 1, 2, 10)   # left
        self._draw_char_rect(x + 5, y + 1, 2, 10)   # right
        self._draw_char_rect(x + 1, y + 5, 6, 2)    # middle
                
    def _draw_char_rect(self, x, y, width, height):
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        glEnd()
    
    def _draw_reset_button(self):
        # Draw reset button in bottom right corner
        button_x = WINDOW_WIDTH - 120
        button_y = 20
        button_width = 100
        button_height = 40
        
        # Draw button background
        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex2f(button_x, button_y)
        glVertex2f(button_x + button_width, button_y)
        glVertex2f(button_x + button_width, button_y + button_height)
        glVertex2f(button_x, button_y + button_height)
        glEnd()
        
        # Draw button border
        glColor3f(0.6, 0.6, 0.6)
        glBegin(GL_LINE_LOOP)
        glVertex2f(button_x, button_y)
        glVertex2f(button_x + button_width, button_y)
        glVertex2f(button_x + button_width, button_y + button_height)
        glVertex2f(button_x, button_y + button_height)
        glEnd()
        
        # Draw "RESET" text
        glColor3f(1.0, 1.0, 1.0)
        self._draw_text(button_x + 20, button_y + 15, "RESET")
    
    def _draw_game_over(self):
        # Draw game over message in center of screen
        message_width = 240
        message_height = 100
        message_x = WINDOW_WIDTH // 2 - message_width // 2
        message_y = WINDOW_HEIGHT // 2 - message_height // 2
        
        # Draw background
        glColor3f(0.8, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex2f(message_x, message_y)
        glVertex2f(message_x + message_width, message_y)
        glVertex2f(message_x + message_width, message_y + message_height)
        glVertex2f(message_x, message_y + message_height)
        glEnd()
        
        # Draw border
        glColor3f(1.0, 1.0, 1.0)
        glBegin(GL_LINE_LOOP)
        glVertex2f(message_x, message_y)
        glVertex2f(message_x + message_width, message_y)
        glVertex2f(message_x + message_width, message_y + message_height)
        glVertex2f(message_x, message_y + message_height)
        glEnd()
        
        # Draw "GAME OVER" text
        glColor3f(1.0, 1.0, 1.0)
        self._draw_text(message_x + 60, message_y + 60, "GAME OVER")
        
        # Draw restart instruction
        glColor3f(0.9, 0.9, 0.9)
        self._draw_text(message_x + 20, message_y + 20, "Click RESET to play again")
    
    def _get_reset_button_bounds(self):
        return (WINDOW_WIDTH - 120, 20, WINDOW_WIDTH - 20, 60)
    
    def _reset_game(self):
        # Reset bunny position
        self.bunny.x = 0
        self.bunny.y = 0
        
        # Reset game state
        self.positive_score = 0
        self.lives = 5
        self.game_over = False
        self.reset_button_visible = False
        
        # Regenerate world
        self._generate_world()
        
    def run(self):
        running = True
        
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1 and (self.reset_button_visible or self.game_over):  # Left click
                        mouse_x, mouse_y = pygame.mouse.get_pos()
                        # Convert pygame coordinates (top-left origin) to OpenGL (bottom-left origin)
                        gl_mouse_y = WINDOW_HEIGHT - mouse_y
                        button_bounds = self._get_reset_button_bounds()
                        if (button_bounds[0] <= mouse_x <= button_bounds[2] and 
                            button_bounds[1] <= gl_mouse_y <= button_bounds[3]):
                            self._reset_game()
                        
            self.update(dt)
            self.draw()
            
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
