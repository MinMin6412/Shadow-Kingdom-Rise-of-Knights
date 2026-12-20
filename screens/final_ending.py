import math
import random
from pathlib import Path
import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT
from ui.fonts import load_font


class FinalEnding:
    def __init__(self, game):
        self.game = game
        self.age = 0.0
        self.scene = 0
        self.leaving = False
        self.title = load_font('Cinzel-Bold.ttf', 36)
        self.font = pygame.font.Font(None, 30)
        self.small = pygame.font.Font(None, 24)
        self.button = pygame.Rect(SCREEN_WIDTH//2-150, 610, 300, 52)
        self.root = Path(__file__).resolve().parents[1] / 'assets'
        self.images = [self.load_image('ending/fall.jpg', 'backgrounds/battle_chapter_05.jpg', 'story/chapter_05.jpg'),
                       self.load_image('ending/reborn.jpg', 'backgrounds/world_map.jpg'),
                       self.load_image('ending/hero.jpg', 'backgrounds/world_map.jpg')]
        rng = random.Random(42)
        self.particles = [(rng.randrange(SCREEN_WIDTH), rng.randrange(SCREEN_HEIGHT), rng.uniform(12, 40), rng.uniform(0, 6)) for _ in range(42)]
        self.shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.shade.fill((8, 9, 18, 110))
        self.fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.fade.fill((0, 0, 0))
        self.zoom_cache = None

    def load_image(self, *paths):
        for path in paths:
            try:
                img = pygame.image.load(str(self.root / path)).convert()
                scale = max(SCREEN_WIDTH/img.get_width(), SCREEN_HEIGHT/img.get_height())
                return pygame.transform.smoothscale(img, (math.ceil(img.get_width()*scale), math.ceil(img.get_height()*scale)))
            except (OSError, pygame.error):
                continue
        return None

    def update(self, dt):
        self.age += max(0, dt)

    def handle_event(self, event):
        if self.leaving or self.age < .45:
            return
        click = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.button.collidepoint(event.pos)
        key = event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN)
        if not (click or key):
            return
        self.game.audio.play_sound('click')
        if self.scene < 3:
            self.scene += 1
            self.age = 0.0
            self.zoom_cache = None
        else:
            self.leaving = True
            self.game.game_data['ending_pending'] = False
            from screens.campaign_progress import CampaignProgress
            self.game.change_screen(CampaignProgress)

    def draw(self, screen):
        w, h = SCREEN_WIDTH, SCREEN_HEIGHT
        x = w//2
        gold = (230, 195, 125)
        screen.fill((17, 24, 38))
        img = self.images[min(self.scene, 2)]
        if img is not None:
            step = min(24, int(self.age*4))
            if self.zoom_cache is None or self.zoom_cache[0] != step:
                scale = 1 + step*.0025
                self.zoom_cache = (step, pygame.transform.smoothscale(img, (int(img.get_width()*scale), int(img.get_height()*scale))))
            zoomed = self.zoom_cache[1]
            screen.blit(zoomed, zoomed.get_rect(center=(x,h//2)))
        screen.blit(self.shade, (0,0))
        for px, py, speed, phase in self.particles:
            yy = int((py-self.age*speed)%h)
            xx = int(px+12*math.sin(self.age+phase))
            pygame.draw.circle(screen, (160,115,95) if self.scene == 0 else gold, (xx,yy), 1+int(speed>30))
        pygame.draw.rect(screen, (8,9,15), (0,0,w,90))
        pygame.draw.rect(screen, (8,9,15), (0,410,w,h-410))
        pygame.draw.line(screen, gold, (0,90), (w,90))
        pygame.draw.line(screen, gold, (0,410), (w,410))
        def text(value, y, font=None, color=gold):
            image = (font or self.font).render(value, True, color)
            screen.blit(image, image.get_rect(center=(x,y)))
        name = str(self.game.game_data.get('player_name') or 'Hero')[:35]
        scenes = [('THE FALL OF DARKNESS', 'The Shadow King has fallen.', 'His reign of darkness is finally over.'),
                  ('A KINGDOM REBORN', 'Light returns to the land.', 'The people of the kingdom can live in peace again.'),
                  ('THE LEGEND OF THE HERO', f'{name}, your courage has restored hope.', 'Achievements: Kingdom Savior | Legendary Victory'),
                  ('GAME CREDITS', 'Shadow Kingdom: Rise of Knights', 'Developed by the Shadow Kingdom project team')]
        heading, line1, line2 = scenes[self.scene]
        text(heading, 45, self.title)
        text(line1, 448, color=(240,237,228))
        text(line2, 485, color=(240,237,228))
        if self.scene == 2:
            text('First clear bonus: 1,000 Gold and 300 XP', 530, self.small)
        elif self.scene == 3:
            text('Built with Python and pygame-ce | Thank you for playing!', 530, self.small)
        else:
            text(f'EPILOGUE  {self.scene+1} / 3', 530, self.small)
        pygame.draw.rect(screen, (50,42,32) if self.button.collidepoint(pygame.mouse.get_pos()) else (25,28,40), self.button, border_radius=6)
        pygame.draw.rect(screen, gold, self.button, 2, border_radius=6)
        text(('CONTINUE','CONTINUE','VIEW CREDITS','CAMPAIGN RECORDS')[self.scene], self.button.centery, self.small)
        text('SPACE / ENTER', 686, self.small, (170,170,180))
        alpha = max(0, int(255*(1-min(1,self.age/.8))))
        if alpha:
            self.fade.set_alpha(alpha)
            screen.blit(self.fade,(0,0))