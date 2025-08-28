"""
Base rendering utilities for OpenGL drawing operations.
"""

import math
from typing import Tuple
from OpenGL.GL import *


class BaseRenderer:
    """Base class for all drawable entities with common rendering utilities."""
    
    @staticmethod
    def draw_circle(x: float, y: float, radius: float, segments: int = 16) -> None:
        """Draw a filled circle at the specified position."""
        glBegin(GL_TRIANGLE_FAN)
        glVertex2f(x, y)
        for i in range(segments + 1):
            angle = i * 2 * math.pi / segments
            glVertex2f(x + radius * math.cos(angle), y + radius * math.sin(angle))
        glEnd()
    
    @staticmethod
    def draw_oval(x: float, y: float, width: float, height: float, segments: int = 16) -> None:
        """Draw a filled oval at the specified position."""
        glBegin(GL_TRIANGLE_FAN)
        glVertex2f(x, y)
        for i in range(segments + 1):
            angle = i * 2 * math.pi / segments
            glVertex2f(x + width * math.cos(angle), y + height * math.sin(angle))
        glEnd()
    
    @staticmethod
    def draw_rect(x: float, y: float, width: float, height: float) -> None:
        """Draw a filled rectangle at the specified position."""
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        glEnd()
    
    @staticmethod
    def draw_triangle(x1: float, y1: float, x2: float, y2: float, x3: float, y3: float) -> None:
        """Draw a filled triangle with the specified vertices."""
        glBegin(GL_TRIANGLES)
        glVertex2f(x1, y1)
        glVertex2f(x2, y2)
        glVertex2f(x3, y3)
        glEnd()


class TextRenderer:
    """Handles text rendering using simple bitmap-style characters."""
    
    CHAR_WIDTH = 8
    CHAR_HEIGHT = 12
    
    def __init__(self):
        self.renderer = BaseRenderer()
    
    def draw_text(self, x: float, y: float, text: str) -> None:
        """Draw text at the specified position."""
        for i, char in enumerate(text):
            char_x = x + i * self.CHAR_WIDTH
            self._draw_character(char_x, y, char)
    
    def _draw_character(self, x: float, y: float, char: str) -> None:
        """Draw a single character at the specified position."""
        if char.isdigit():
            self._draw_digit(x, y, int(char))
        else:
            char_method = getattr(self, f'_draw_{char.lower()}_char', None)
            if char_method:
                char_method(x, y)
    
    def _draw_char_rect(self, x: float, y: float, width: float, height: float) -> None:
        """Helper method for drawing character segments."""
        self.renderer.draw_rect(x, y, width, height)
    
    def _draw_digit(self, x: float, y: float, digit: int) -> None:
        """Draw a digit using 7-segment display style."""
        segments = {
            0: ['top', 'bottom', 'left', 'right'],
            1: ['right'],
            2: ['top', 'middle', 'bottom', 'top_right', 'bottom_left'],
            3: ['top', 'middle', 'bottom', 'right'],
            4: ['middle', 'top_left', 'right'],
            5: ['top', 'middle', 'bottom', 'top_left', 'bottom_right'],
            6: ['top', 'middle', 'bottom', 'left', 'bottom_right'],
            7: ['top', 'right'],
            8: ['top', 'middle', 'bottom', 'left', 'right'],
            9: ['top', 'middle', 'bottom', 'top_left', 'right']
        }
        
        for segment in segments.get(digit, []):
            self._draw_digit_segment(x, y, segment)
    
    def _draw_digit_segment(self, x: float, y: float, segment: str) -> None:
        """Draw individual segments of a digit."""
        if segment == 'top':
            self._draw_char_rect(x + 1, y + 9, 6, 2)
        elif segment == 'middle':
            self._draw_char_rect(x + 1, y + 5, 6, 2)
        elif segment == 'bottom':
            self._draw_char_rect(x + 1, y + 1, 6, 2)
        elif segment == 'left':
            self._draw_char_rect(x + 1, y + 1, 2, 10)
        elif segment == 'right':
            self._draw_char_rect(x + 5, y + 1, 2, 10)
        elif segment == 'top_left':
            self._draw_char_rect(x + 1, y + 5, 2, 6)
        elif segment == 'top_right':
            self._draw_char_rect(x + 5, y + 7, 2, 4)
        elif segment == 'bottom_left':
            self._draw_char_rect(x + 1, y + 1, 2, 4)
        elif segment == 'bottom_right':
            self._draw_char_rect(x + 5, y + 1, 2, 4)
    
    # Character drawing methods
    def _draw_x_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 1, 2, 3)
        self._draw_char_rect(x + 5, y + 1, 2, 3)
        self._draw_char_rect(x + 3, y + 4, 2, 3)
        self._draw_char_rect(x + 1, y + 8, 2, 3)
        self._draw_char_rect(x + 5, y + 8, 2, 3)
    
    def _draw_colon_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 3, y + 3, 2, 2)
        self._draw_char_rect(x + 3, y + 7, 2, 2)
    
    def _draw_l_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 1, y + 1, 6, 2)
    
    def _draw_e_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 1, y + 1, 6, 2)
        self._draw_char_rect(x + 1, y + 5, 5, 2)
        self._draw_char_rect(x + 1, y + 9, 6, 2)
    
    def _draw_f_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 1, y + 5, 5, 2)
        self._draw_char_rect(x + 1, y + 9, 6, 2)
    
    def _draw_t_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 9, 6, 2)
        self._draw_char_rect(x + 3, y + 1, 2, 10)
    
    def _draw_r_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 1, y + 9, 5, 2)
        self._draw_char_rect(x + 1, y + 5, 5, 2)
        self._draw_char_rect(x + 5, y + 7, 2, 4)
        self._draw_char_rect(x + 4, y + 1, 3, 4)
    
    def _draw_s_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 9, 6, 2)
        self._draw_char_rect(x + 1, y + 5, 6, 2)
        self._draw_char_rect(x + 1, y + 1, 6, 2)
        self._draw_char_rect(x + 1, y + 7, 2, 4)
        self._draw_char_rect(x + 5, y + 1, 2, 4)
    
    def _draw_g_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 9, 6, 2)
        self._draw_char_rect(x + 1, y + 1, 6, 2)
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 5, y + 1, 2, 4)
        self._draw_char_rect(x + 3, y + 5, 4, 2)
    
    def _draw_a_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 9, 6, 2)
        self._draw_char_rect(x + 1, y + 5, 6, 2)
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 5, y + 1, 2, 10)
    
    def _draw_m_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 5, y + 1, 2, 10)
        self._draw_char_rect(x + 3, y + 7, 2, 4)
    
    def _draw_o_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 9, 6, 2)
        self._draw_char_rect(x + 1, y + 1, 6, 2)
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 5, y + 1, 2, 10)
    
    def _draw_v_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 7, 2, 4)
        self._draw_char_rect(x + 5, y + 7, 2, 4)
        self._draw_char_rect(x + 2, y + 3, 2, 4)
        self._draw_char_rect(x + 4, y + 3, 2, 4)
        self._draw_char_rect(x + 3, y + 1, 2, 2)
    
    def _draw_c_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 9, 6, 2)
        self._draw_char_rect(x + 1, y + 1, 6, 2)
        self._draw_char_rect(x + 1, y + 1, 2, 10)
    
    def _draw_i_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 3, y + 1, 2, 10)
    
    def _draw_k_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 3, y + 5, 4, 2)
        self._draw_char_rect(x + 3, y + 7, 2, 2)
        self._draw_char_rect(x + 5, y + 9, 2, 2)
        self._draw_char_rect(x + 5, y + 1, 2, 2)
    
    def _draw_p_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 1, y + 9, 5, 2)
        self._draw_char_rect(x + 1, y + 5, 5, 2)
        self._draw_char_rect(x + 5, y + 7, 2, 4)
    
    def _draw_y_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 7, 2, 4)
        self._draw_char_rect(x + 5, y + 7, 2, 4)
        self._draw_char_rect(x + 3, y + 1, 2, 6)
    
    def _draw_n_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 5, y + 1, 2, 10)
        self._draw_char_rect(x + 3, y + 7, 2, 4)
    
    def _draw_h_char(self, x: float, y: float) -> None:
        self._draw_char_rect(x + 1, y + 1, 2, 10)
        self._draw_char_rect(x + 5, y + 1, 2, 10)
        self._draw_char_rect(x + 1, y + 5, 6, 2)
