import pygame
import math
from effects.particles import ParticleSystem
from ui.text_effects import metallic_text
from settings import BACKGROUND_DIR
from ui.background import Background
from ui.fonts import load_font


from settings import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    GAME_VERSION,
    DARK_BLUE,
    GOLD,
    WHITE
)

from ui.button import Button


class MainMenu:

    def __init__(self, game):

        self.game = game
        self.game.audio.play_music(
            "menu_theme.mp3"
        )
        self.background = Background(
            BACKGROUND_DIR / "menu_background.jpg"
        )

        self.age = 0.0
        self.camera_tick = -1
        path = BACKGROUND_DIR / "menu_cinematic.jpg"
        self.scene = pygame.image.load(str(path)).convert() if path.is_file() else None
        self.camera_frame = None
        self.shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        for x in range(SCREEN_WIDTH):
            alpha = int(150 * max(0, 1 - x / 680))
            pygame.draw.line(self.shade, (3, 6, 12, alpha), (x, 0), (x, SCREEN_HEIGHT))
        self.fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.fade.fill((0, 0, 0))
        self.particles = ParticleSystem(count=40)

        # Fonts
        self.title_font = load_font(
            "Cinzel-Bold.ttf", 76
        )

        self.subtitle_font = load_font(
            "Cinzel-Regular.ttf", 26
        )

        self.button_font = load_font(
            "Cinzel-Bold.ttf", 22
        )

        self.small_font = load_font(
            "Cinzel-Regular.ttf", 15
        )

        self.title1 = metallic_text(
            self.title_font, "SHADOW"
        )

        self.title2 = metallic_text(
            self.title_font, "KINGDOM"
        )

        self.subtitle = self.subtitle_font.render("RISE OF KNIGHTS", True, WHITE)
        self.version_label = self.small_font.render(f"VERSION {GAME_VERSION}", True, (130, 140, 155))

        # Button settings
        x = 80
        y = 340
        width = 320
        height = 55
        spacing = 70

        # Create buttons
        self.buttons = {
            "new_game": Button(
                x, y, width, height,
                "NEW GAME", self.button_font
            ),

            "continue": Button(
                x, y + spacing, width, height,
                "CONTINUE", self.button_font
            ),

            "settings": Button(
                x, y + spacing * 2, width, height,
                "SETTINGS", self.button_font
            ),

            "exit": Button(
                x, y + spacing * 3, width, height,
                "EXIT GAME", self.button_font
            )
        }

    

    def handle_event(self, event):

        for name, button in self.buttons.items():

            if button.is_clicked(event):

                self.game.audio.play_sound("click")

                if name == "new_game":

                    self.game.game_data = {"selected_class": None, "player_name": None, "level": 1, "lives": 3}
                    self.game.team_manager.reset()
                    self.game.active_save_slot = None
                    from screens.character_selection import CharacterSelection

                    self.game.change_screen(
                        CharacterSelection
                    )

                elif name == "continue":

                    from screens.save_slots import SaveSlots
                    self.game.change_screen(lambda game: SaveSlots(game, "continue"))

                elif name == "settings":

                    from screens.settings_screen import SettingsScreen
                    self.game.change_screen(SettingsScreen)

                elif name == "exit":

                    self.game.running = False



    
    def update(self, dt):
        self.age += max(0.0, dt)

        if self.game.particles_enabled:
            self.particles.update(dt)

        mouse_pos = pygame.mouse.get_pos()

        for button in self.buttons.values():

            was_hovered = button.hovered

            button.update(mouse_pos, dt)

            if button.hovered and not was_hovered:

                self.game.audio.play_sound("hover")

    def draw(self, screen):

        if self.scene is None:
            self.background.draw(screen)
        else:
            tick = int(self.age * 20)
            if tick != self.camera_tick:
                self.camera_tick = tick
                zoom = 1.025 + 0.025 * (1 - math.cos(self.age * 0.24))
                w, h = int(SCREEN_WIDTH * zoom), int(SCREEN_HEIGHT * zoom)
                self.camera_frame = pygame.transform.smoothscale(self.scene, (w, h))
            screen.blit(self.camera_frame, self.camera_frame.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
        screen.blit(self.shade, (0, 0))
        if self.game.particles_enabled:
            self.particles.draw(screen)

        screen.blit(self.title1, (80, 90))
        screen.blit(self.title2, (80, 165))
        screen.blit(self.subtitle, (85, 250))

        # Decorative line
        pygame.draw.line(
            screen, GOLD,
            (80, 300), (400, 300), 2
        )

        pygame.draw.line(screen, (125, 100, 60), (80, 305), (400, 305), 1)
        for x in (80, 240, 400):
            pygame.draw.polygon(screen, GOLD, [(x, 295), (x+5, 300), (x, 305), (x-5, 300)])
        # Draw buttons
        for button in self.buttons.values():
            button.draw(screen)

        screen.blit(self.version_label, (80, SCREEN_HEIGHT - 35))
        if self.age < 0.9:
            self.fade.set_alpha(int(255 * (1 - self.age / 0.9)))
            screen.blit(self.fade, (0, 0))