
import pygame

from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class Transition:

    def __init__(self):

        self.active = False
        self.alpha = 0.0
        self.speed = 450

        self.state = "idle"
        self.callback = None

        self.overlay = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        self.overlay.fill((0, 0, 0))

    def start(self, callback):

        if self.active:
            return

        self.active = True
        self.alpha = 0.0

        self.state = "fade_out"
        self.callback = callback

    def update(self, dt):

        if not self.active:
            return

        if self.state == "fade_out":

            self.alpha += self.speed * dt

            if self.alpha >= 255:

                self.alpha = 255

                if self.callback is not None:

                    self.callback()
                    self.callback = None

                self.state = "fade_in"

        elif self.state == "fade_in":

            self.alpha -= self.speed * dt

            if self.alpha <= 0:

                self.alpha = 0

                self.active = False
                self.state = "idle"

    def draw(self, screen):

        if not self.active:
            return

        self.overlay.set_alpha(
            int(self.alpha)
        )

        screen.blit(
            self.overlay, (0, 0)
        )
