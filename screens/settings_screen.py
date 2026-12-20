import pygame
from settings import MUSIC_VOLUME, SFX_VOLUME
from ui.fonts import load_font


class SettingsScreen:
    def __init__(self, game):
        self.game = game
        self.title = load_font('Cinzel-Bold.ttf', 36)
        self.font = pygame.font.Font(None, 30)
        self.tracks = [pygame.Rect(110, 240, 440, 24), pygame.Rect(110, 370, 440, 24)]
        self.reset = pygame.Rect(110, 610, 440, 50)
        self.display = [pygame.Rect(690+i*245, 200, 225, 45) for i in range(2)]
        self.rates = [pygame.Rect(690+i*160, 320, 145, 45) for i in range(3)]
        self.particles = pygame.Rect(690, 410, 465, 45)
        self.counter = pygame.Rect(690, 475, 465, 45)
        self.message = "Changes apply immediately."
        self.back = pygame.Rect(730, 610, 300, 50)
        self.drag = None

    def persist(self):
        self.message = "Settings saved." if self.game.save_settings() else "Settings not saved. Check directory permissions."

    def update(self, dt):
        pass

    def change_volume(self, index, x):
        track = self.tracks[index]
        value = max(0.0, min(1.0, (x - track.left) / track.width))
        setter = (self.game.audio.set_music_volume, self.game.audio.set_sfx_volume)[index]
        setter(value)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, track in enumerate(self.tracks):
                if track.inflate(20, 24).collidepoint(event.pos):
                    self.drag = index
                    self.change_volume(index, event.pos[0])
                    return
            for enabled, rect in zip((False, True), self.display):
                if rect.collidepoint(event.pos):
                    self.set_display(enabled)
                    return
            for rate, rect in zip((30, 60, 120), self.rates):
                if rect.collidepoint(event.pos):
                    self.game.fps_limit = rate
                    self.persist()
                    return
            if self.particles.collidepoint(event.pos):
                self.game.particles_enabled = not self.game.particles_enabled
                self.persist()
                return
            if self.counter.collidepoint(event.pos):
                self.game.show_fps = not self.game.show_fps
                self.persist()
                return
            if self.reset.collidepoint(event.pos):
                self.set_display(False)
                self.game.fps_limit = 60
                self.game.particles_enabled = True
                self.game.show_fps = False
                self.game.audio.set_music_volume(MUSIC_VOLUME)
                self.game.audio.set_sfx_volume(SFX_VOLUME)
                self.persist()
                self.game.audio.play_sound('click')
            elif self.back.collidepoint(event.pos):
                self.persist()
                self.game.audio.play_sound('click')
                from screens.main_menu import MainMenu
                self.game.change_screen(MainMenu)
        elif event.type == pygame.MOUSEMOTION and self.drag is not None:
            if event.buttons[0]:
                self.change_volume(self.drag, event.pos[0])
            else:
                self.persist()
                self.drag = None
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.drag == 1:
                self.game.audio.play_sound('click')
            if self.drag is not None:
                self.persist()
            self.drag = None

    def set_display(self, enabled):
        try:
            self.game.set_fullscreen(enabled)
            self.persist()
        except pygame.error:
            self.message = "Display mode unavailable."

    def option(self, screen, rect, label, active):
        color = (220, 185, 115) if active else (110, 125, 145)
        pygame.draw.rect(screen, (40, 49, 65), rect, border_radius=5)
        pygame.draw.rect(screen, color, rect, 2, border_radius=5)
        self.text(screen, label, rect.center, color=color)

    def text(self, screen, text, center, font=None, color=(220, 185, 115)):
        surface = (font or self.font).render(text, True, color)
        screen.blit(surface, surface.get_rect(center=center))

    def draw(self, screen):
        screen.fill((15, 23, 36))
        self.text(screen, 'GAME SETTINGS', (640, 65), self.title)
        self.text(screen, 'AUDIO SETTINGS', (330, 135))
        for track, name, value in zip(self.tracks, ('Music Volume', 'Sound Effects'), (self.game.audio.music_volume, self.game.audio.sfx_volume)):
            self.text(screen, f'{name} — {round(value * 100)}%', (330, track.y - 38))
            pygame.draw.rect(screen, (48, 60, 77), track, border_radius=12)
            if value > 0:
                pygame.draw.rect(screen, (180, 145, 80), (track.x, track.y, round(track.width * value), track.height), border_radius=12)
            pygame.draw.circle(screen, (240, 218, 165), (track.x + round(track.width * value), track.centery), 15)
        for rect, label in ((self.reset, 'RESET TO DEFAULT'), (self.back, 'MAIN MENU')):
            pygame.draw.rect(screen, (40, 49, 65), rect, border_radius=5)
            pygame.draw.rect(screen, (180, 145, 80), rect, 2, border_radius=5)
            self.text(screen, label, rect.center)
        self.text(screen, 'DISPLAY & PERFORMANCE', (925, 135))
        for enabled, rect in zip((False, True), self.display):
            self.option(screen, rect, 'FULLSCREEN' if enabled else 'WINDOWED', self.game.fullscreen == enabled)
        self.text(screen, 'Frame Rate Limit', (925, 285))
        for rate, rect in zip((30, 60, 120), self.rates):
            self.option(screen, rect, f'{rate} FPS', self.game.fps_limit == rate)
        self.option(screen, self.particles, 'Menu Particles: ' + ('ON' if self.game.particles_enabled else 'OFF'), self.game.particles_enabled)
        self.option(screen, self.counter, 'FPS Counter: ' + ('ON' if self.game.show_fps else 'OFF'), self.game.show_fps)
        self.text(screen, self.message, (640, 565), color=(180, 190, 205))