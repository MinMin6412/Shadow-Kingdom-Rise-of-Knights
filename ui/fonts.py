
import pygame

from settings import FONT_DIR


def load_font(filename, size):

    font_path = FONT_DIR / filename

    if font_path.is_file():
        return pygame.font.Font(
            str(font_path), size
        )

    return pygame.font.SysFont(
        "serif", size
    )
