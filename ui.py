"""
User interface rendering system.
"""

import math
from typing import Tuple
from OpenGL.GL import *
from OpenGL.GLU import *

from config import *
from renderer import BaseRenderer, TextRenderer


class UIRenderer:
    """Handles all user interface rendering."""
    
    def __init__(self):
        self.text_renderer = TextRenderer()
        self.base_renderer = BaseRenderer()
    
    def setup_ui_projection(self) -> None:
        """Set up OpenGL projection for UI rendering."""
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
        
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
    
    def draw_game_ui(self, score: int, lives: int, carrots_left: int) -> None:
        """Draw the main game UI elements."""
        # UI background
        glColor3f(*UI_BACKGROUND)
        self.base_renderer.draw_rect(10, WINDOW_HEIGHT - 90, 340, 80)
        
        # Score display
        self._draw_carrot_icon(25, WINDOW_HEIGHT - 30)
        glColor3f(*UI_TEXT)
        self.text_renderer.draw_text(50, WINDOW_HEIGHT - 35, f"x{score}")
        
        # Lives display
        self._draw_heart_icon(120, WINDOW_HEIGHT - 30)
        glColor3f(*UI_TEXT)
        self.text_renderer.draw_text(145, WINDOW_HEIGHT - 35, f"x{lives}")
        
        # Carrots remaining
        self._draw_carrot_icon(25, WINDOW_HEIGHT - 65)
        glColor3f(*UI_TEXT)
        self.text_renderer.draw_text(50, WINDOW_HEIGHT - 70, f"Left: {carrots_left}")
    
    def draw_reset_button(self) -> None:
        """Draw the reset button."""
        button_bounds = self.get_reset_button_bounds()
        x, y, width, height = button_bounds[0], button_bounds[1], 100, 40
        
        # Button background
        glColor3f(*UI_BUTTON_BG)
        self.base_renderer.draw_rect(x, y, width, height)
        
        # Button border
        glColor3f(*UI_BUTTON_BORDER)
        glBegin(GL_LINE_LOOP)
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        glEnd()
        
        # Button text
        glColor3f(*UI_BUTTON_TEXT)
        self.text_renderer.draw_text(x + 20, y + 15, "RESET")
    
    def draw_game_over_screen(self) -> None:
        """Draw the game over message."""
        message_width = 240
        message_height = 100
        message_x = WINDOW_WIDTH // 2 - message_width // 2
        message_y = WINDOW_HEIGHT // 2 - message_height // 2
        
        # Background
        glColor3f(*GAME_OVER_BG)
        self.base_renderer.draw_rect(message_x, message_y, message_width, message_height)
        
        # Border
        glColor3f(*UI_TEXT)
        glBegin(GL_LINE_LOOP)
        glVertex2f(message_x, message_y)
        glVertex2f(message_x + message_width, message_y)
        glVertex2f(message_x + message_width, message_y + message_height)
        glVertex2f(message_x, message_y + message_height)
        glEnd()
        
        # Text
        glColor3f(*UI_TEXT)
        self.text_renderer.draw_text(message_x + 60, message_y + 60, "GAME OVER")
        self.text_renderer.draw_text(message_x + 20, message_y + 20, "Click RESET to play again")
    
    def get_reset_button_bounds(self) -> Tuple[float, float, float, float]:
        """Get reset button bounds (x1, y1, x2, y2)."""
        return (WINDOW_WIDTH - 120, 20, WINDOW_WIDTH - 20, 60)
    
    def _draw_carrot_icon(self, x: float, y: float) -> None:
        """Draw a small carrot icon for UI."""
        glPushMatrix()
        glTranslatef(x, y, 0)
        glScalef(0.5, 0.5, 1.0)
        
        # Carrot body
        glColor3f(*CARROT_ORANGE)
        self.base_renderer.draw_triangle(0, 8, -4, -4, 4, -4)
        
        # Carrot leaves
        glColor3f(*CARROT_GREEN)
        for i in range(3):
            angle = i * 2 * math.pi / 3
            x_offset = 2 * math.cos(angle)
            y_offset = 8 + 2 * math.sin(angle)
            self.base_renderer.draw_triangle(
                x_offset, y_offset,
                x_offset - 1, y_offset + 3,
                x_offset + 1, y_offset + 3
            )
        
        glPopMatrix()
    
    def _draw_heart_icon(self, x: float, y: float) -> None:
        """Draw a heart icon for lives display."""
        glPushMatrix()
        glTranslatef(x, y, 0)
        glScalef(0.8, 0.8, 1.0)
        
        # Heart shape using two circles and a triangle
        glColor3f(1.0, 0.2, 0.3)
        
        # Heart circles
        self.base_renderer.draw_circle(-2, 2, 3)
        self.base_renderer.draw_circle(2, 2, 3)
        
        # Heart triangle
        self.base_renderer.draw_triangle(-4, 0, 4, 0, 0, -5)
        
        glPopMatrix()
