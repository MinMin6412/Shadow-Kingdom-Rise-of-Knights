
import pygame
from core.team_manager import TeamManager
from core.audio import AudioManager
from core.config_manager import ConfigManager
from effects.transition import Transition

from settings import (
    GAME_TITLE,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS
)

from screens.main_menu import MainMenu


class Game:

    def __init__(self):

        pygame.init()

        self.config = ConfigManager()
        config = self.config.load()
        self.fullscreen = False
        self.fps_limit = config["fps_limit"]
        self.particles_enabled = config["particles_enabled"]
        self.show_fps = config["show_fps"]
        self.fps_font = pygame.font.Font(None, 24)

        self.window_flags = (
            pygame.RESIZABLE | pygame.SCALED
        )

        self.screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            self.window_flags
        )

        pygame.display.set_caption(GAME_TITLE)

        self.clock = pygame.time.Clock()
        self.running = True
        self.dt = 0.0

        self.audio = AudioManager()
        self.audio.set_music_volume(config["music_volume"])
        self.audio.set_sfx_volume(config["sfx_volume"])
        self.active_save_slot = None
        if config["fullscreen"]:
            try:
                self.set_fullscreen(True)
            except pygame.error:
                print("Fullscreen unavailable; using windowed mode.")
        self.team_manager = TeamManager()
        self.game_data = {
            "selected_class": None,
            "player_name": None,
            "level": 1
        }

        self.transition = Transition()
        self.current_screen = MainMenu(self)
        # self.current_screen = MainMenu(self)

    
    def change_screen(self, screen_class):

        if self.transition.active:
            return

        def switch():

            self.current_screen = screen_class(self)
            self.audio.sync_screen(self.current_screen, self.game_data)

        self.transition.start(switch)


    def toggle_fullscreen(self):

        self.set_fullscreen(not self.fullscreen)

    def set_fullscreen(self, enabled):
        if enabled == self.fullscreen:
            return
        flags = pygame.FULLSCREEN | pygame.SCALED if enabled else self.window_flags
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), flags)
        self.fullscreen = enabled

    def save_settings(self):
        try:
            self.config.save(dict(music_volume=self.audio.music_volume,
                sfx_volume=self.audio.sfx_volume, fullscreen=self.fullscreen,
                fps_limit=self.fps_limit, particles_enabled=self.particles_enabled,
                show_fps=self.show_fps))
            return True
        except OSError as error:
            print("Settings save failed:", error)
            return False

    def handle_events(self):

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_F11:
                    try:
                        self.toggle_fullscreen()
                        self.save_settings()
                    except pygame.error as error:
                        print("Display change failed:", error)
                    continue

                elif event.key == pygame.K_ESCAPE:

                    if self.fullscreen:
                        try:
                            self.toggle_fullscreen()
                            self.save_settings()
                        except pygame.error as error:
                            print("Display change failed:", error)
                        continue
                    # Windowed Escape belongs to the active screen, not global quit.

            if not self.transition.active:

                self.current_screen.handle_event(event)
    def update(self):

        self.current_screen.update(self.dt)
        self.transition.update(self.dt)


    def render(self):

        self.current_screen.draw(self.screen)
        self.transition.draw(self.screen)

        if self.show_fps:
            label = self.fps_font.render(f"FPS: {self.clock.get_fps():.0f}", True, (255, 255, 255), (15, 23, 36))
            self.screen.blit(label, (SCREEN_WIDTH - label.get_width() - 12, 10))

        pygame.display.flip()

    def run(self):

        while self.running:

            self.dt = self.clock.tick(self.fps_limit) / 1000.0

            self.handle_events()

            if not self.running:
                break

            self.update()
            self.render()

        self.save_settings()
        pygame.quit()