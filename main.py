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
            
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        
        # Hopping animation
        hop_offset = abs(math.sin(self.hop_time)) * 0.05
        glTranslatef(0, 0, hop_offset)
        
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
        self.positive_score = 0
        self.negative_score = 0
        self.clock = pygame.time.Clock()
        
        # Generate world
        self._generate_world()
        
    def _generate_world(self):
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
            
        # Check carrot collection
        for carrot in self.carrots[:]:
            if self._check_collision(self.bunny, carrot):
                self.carrots.remove(carrot)
                self.positive_score += 1
                
        # Check bee collision
        for bee in self.bees[:]:
            if self._check_collision(self.bunny, bee):
                self.bees.remove(bee)
                self.negative_score += 1
                # Respawn bee elsewhere
                x = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
                y = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
                self.bees.append(Bee(x, y))
                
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
        
        # Draw bee icon and negative score  
        self._draw_ui_bee(120, WINDOW_HEIGHT - 30)
        glColor3f(1.0, 1.0, 1.0)
        self._draw_text(145, WINDOW_HEIGHT - 35, f"x{self.negative_score}")
        
        # Draw carrots left with icon
        self._draw_ui_carrot(25, WINDOW_HEIGHT - 65)
        glColor3f(1.0, 1.0, 1.0)
        carrots_left = len(self.carrots)
        self._draw_text(50, WINDOW_HEIGHT - 70, f"Left: {carrots_left}")
        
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
                
    def _draw_char_rect(self, x, y, width, height):
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        glEnd()
        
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
                        
            self.update(dt)
            self.draw()
            
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
