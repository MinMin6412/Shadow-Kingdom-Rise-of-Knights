
import pygame

from settings import (
    GAME_TITLE,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    DARK_BLUE,
    GOLD,
    WHITE
)


class Game:

    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        pygame.display.set_caption(GAME_TITLE)

        self.clock = pygame.time.Clock()
        self.running = True
        self.dt = 0.0

        self.title_font = pygame.font.Font(None, 80)
        self.subtitle_font = pygame.font.Font(None, 32)

    def handle_events(self):

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

    def update(self):
        pass

    def render(self):

        self.screen.fill(DARK_BLUE)

        title = self.title_font.render(
            "SHADOW KINGDOM", True, GOLD
        )

        subtitle = self.subtitle_font.render(
            "RISE OF KNIGHTS", True, WHITE
        )

        title_rect = title.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30)
        )

        subtitle_rect = subtitle.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30)
        )

        self.screen.blit(title, title_rect)
        self.screen.blit(subtitle, subtitle_rect)

        pygame.display.flip()

    def run(self):

        while self.running:

            self.dt = self.clock.tick(FPS) / 1000.0

            self.handle_events()

            if not self.running:
                break

            self.update()
            self.render()

        pygame.quit()
