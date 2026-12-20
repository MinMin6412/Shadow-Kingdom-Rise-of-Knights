import pygame
from core.save_manager import SaveManager
from ui.fonts import load_font

class LoadCheckpoint:
    def __init__(self, game):
        self.game = game
        self.font = load_font('Cinzel-Bold.ttf', 24)
        self.confirm = pygame.Rect(360, 400, 260, 55)
        self.cancel = pygame.Rect(660, 400, 260, 55)
        self.message = 'Loading replaces your current unsaved progress.'

    def update(self, dt):
        pass

    def handle_event(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        from screens.world_map import WorldMap
        if self.cancel.collidepoint(event.pos):
            self.game.change_screen(WorldMap)
        elif self.confirm.collidepoint(event.pos):
            if self.game.transition.active:
                return
            try:
                SaveManager().load(self.game)
            except (OSError, ValueError, TypeError):
                self.message = 'Save missing or invalid. Current progress unchanged.'
                return
            self.game.change_screen(WorldMap)

    def draw(self, screen):
        screen.fill((15,23,36))
        gold = (220,185,115)
        def text(label, center):
            image = self.font.render(label, True, gold)
            screen.blit(image, image.get_rect(center=center))
        text('LOAD CHECKPOINT - SLOT 1', (640,180))
        text(self.message, (640,300))
        for rect, label in ((self.confirm,'LOAD'), (self.cancel,'CANCEL')):
            pygame.draw.rect(screen,(34,45,60),rect,border_radius=6)
            pygame.draw.rect(screen,gold,rect,2,border_radius=6)
            text(label,rect.center)