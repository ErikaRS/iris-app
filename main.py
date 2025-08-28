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
        # Generate carrots
        for _ in range(25):
            x = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            y = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            self.carrots.append(Carrot(x, y))
            
        # Generate bees
        for _ in range(12):
            x = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            y = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            self.bees.append(Bee(x, y))
            
        # Generate obstacles (more for increased density)
        for _ in range(25):
            x = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            y = random.uniform(-WORLD_SIZE/2 + 1, WORLD_SIZE/2 - 1)
            # Make sure obstacles don't spawn on bunny
            if math.sqrt(x*x + y*y) > 1.0:
                self.obstacles.append(Obstacle(x, y))
    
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
        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex2f(10, WINDOW_HEIGHT - 80)
        glVertex2f(300, WINDOW_HEIGHT - 80)
        glVertex2f(300, WINDOW_HEIGHT - 10)
        glVertex2f(10, WINDOW_HEIGHT - 10)
        glEnd()
        
        # Draw positive score as carrot icons
        for i in range(min(self.positive_score, 20)):  # Max 20 carrots to display
            x = 20 + (i % 10) * 25
            y = WINDOW_HEIGHT - 30 + (i // 10) * -20
            self._draw_ui_carrot(x, y)
            
        # Draw negative score as bee icons
        for i in range(min(self.negative_score, 15)):  # Max 15 bees to display
            x = 20 + (i % 10) * 25
            y = WINDOW_HEIGHT - 55 + (i // 10) * -20
            self._draw_ui_bee(x, y)
            
        # Draw carrots remaining count using simple shapes
        carrots_left = len(self.carrots)
        self._draw_number(260, WINDOW_HEIGHT - 25, carrots_left)
        
        # Draw "carrots left" label with a small carrot icon
        self._draw_ui_carrot(240, WINDOW_HEIGHT - 25)
        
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
        
    def _draw_number(self, x, y, number):
        # Simple number display using rectangles (basic digit shapes)
        str_num = str(number)
        digit_width = 12
        
        for i, digit_char in enumerate(str_num):
            digit = int(digit_char)
            digit_x = x + i * digit_width
            
            glColor3f(1.0, 1.0, 1.0)  # White digits
            
            # Very basic digit shapes (just rectangles for simplicity)
            if digit == 0:
                self._draw_digit_rect(digit_x, y, 8, 12)
                self._draw_digit_rect(digit_x + 2, y + 2, 4, 8)
                glColor3f(0.2, 0.2, 0.2)  # Cut out middle
                self._draw_digit_rect(digit_x + 2, y + 2, 4, 8)
            elif digit == 1:
                glColor3f(1.0, 1.0, 1.0)
                self._draw_digit_rect(digit_x + 3, y, 2, 12)
            elif digit == 2:
                glColor3f(1.0, 1.0, 1.0)
                self._draw_digit_rect(digit_x, y, 8, 4)
                self._draw_digit_rect(digit_x, y + 4, 8, 4)
                self._draw_digit_rect(digit_x, y + 8, 8, 4)
            elif digit == 3:
                glColor3f(1.0, 1.0, 1.0)
                self._draw_digit_rect(digit_x, y, 8, 4)
                self._draw_digit_rect(digit_x, y + 4, 8, 4)
                self._draw_digit_rect(digit_x, y + 8, 8, 4)
                self._draw_digit_rect(digit_x + 6, y, 2, 12)
            elif digit == 4:
                glColor3f(1.0, 1.0, 1.0)
                self._draw_digit_rect(digit_x, y + 8, 8, 4)
                self._draw_digit_rect(digit_x, y + 6, 2, 6)
                self._draw_digit_rect(digit_x + 6, y, 2, 12)
            elif digit == 5:
                glColor3f(1.0, 1.0, 1.0)
                self._draw_digit_rect(digit_x, y, 8, 4)
                self._draw_digit_rect(digit_x, y + 4, 8, 4)
                self._draw_digit_rect(digit_x, y + 8, 8, 4)
            elif digit == 6:
                glColor3f(1.0, 1.0, 1.0)
                self._draw_digit_rect(digit_x, y, 8, 12)
                glColor3f(0.2, 0.2, 0.2)
                self._draw_digit_rect(digit_x + 2, y + 8, 4, 4)
            elif digit == 7:
                glColor3f(1.0, 1.0, 1.0)
                self._draw_digit_rect(digit_x, y + 8, 8, 4)
                self._draw_digit_rect(digit_x + 6, y, 2, 12)
            elif digit == 8:
                glColor3f(1.0, 1.0, 1.0)
                self._draw_digit_rect(digit_x, y, 8, 12)
                glColor3f(0.2, 0.2, 0.2)
                self._draw_digit_rect(digit_x + 2, y + 2, 4, 3)
                self._draw_digit_rect(digit_x + 2, y + 7, 4, 3)
            elif digit == 9:
                glColor3f(1.0, 1.0, 1.0)
                self._draw_digit_rect(digit_x, y, 8, 12)
                glColor3f(0.2, 0.2, 0.2)
                self._draw_digit_rect(digit_x + 2, y + 2, 4, 4)
                
    def _draw_digit_rect(self, x, y, width, height):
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
