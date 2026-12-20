
import pygame

from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class Background:

    def __init__(self, image_path):

        self.image = pygame.image.load(
            str(image_path)
        ).convert()

        self.image = pygame.transform.smoothscale(
            self.image,
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        self.overlay = self.create_overlay()

    def create_overlay(self):

        overlay = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

        for x in range(SCREEN_WIDTH):

            alpha = int(
                220 * (1 - x / (SCREEN_WIDTH - 1))
            )

            pygame.draw.line(
                overlay,
                (0, 0, 0, alpha),
                (x, 0),
                (x, SCREEN_HEIGHT - 1)
            )

        return overlay

    def draw(self, screen):

        screen.blit(self.image, (0, 0))
        screen.blit(self.overlay, (0, 0))
