import pygame
from pathlib import Path
import math
from combat.campaign import Campaign
from combat.chapter_balance import prepare_enemies, chapter_balance
from data.story_data import Dialogue
from settings import SCREEN_WIDTH, SCREEN_HEIGHT
from ui.fonts import load_font
from effects.story_effects import StoryEffects


class StoryDialogue:
    def __init__(self, game):
        self.game = game
        self.chapter = game.game_data['active_chapter']
        self.dialogue = Dialogue(self.chapter)
        self.title = load_font('Cinzel-Bold.ttf', 32)
        self.font = pygame.font.Font(None, 30)
        self.small = pygame.font.Font(None, 24)
        self.back = pygame.Rect(50, 630, 200, 48)
        self.skip = pygame.Rect(280, 630, 200, 48)
        self.next = pygame.Rect(950, 630, 280, 48)
        self.leaving = False
        self.age = 0.0
        self.scene_age = 0.0
        self.scene_index = 0
        root = Path(__file__).resolve().parents[1] / 'assets'
        self.background = None
        for path in (root / 'story' / f'chapter_{self.chapter:02d}.jpg',
                     root / 'backgrounds' / f'battle_chapter_{self.chapter:02d}.jpg'):
            try:
                self.background = pygame.image.load(str(path)).convert()
                break
            except (OSError, pygame.error):
                pass
        self.shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.shade.fill((5, 8, 16, 45))
        self.fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.fade.fill((0, 0, 0))
        self.cached_size = None
        self.scaled = None
        self.effects = StoryEffects(self.chapter, SCREEN_WIDTH, SCREEN_HEIGHT)

    def update(self, dt):
        dt = max(0.0, min(dt, 0.1))
        self.age += dt
        self.scene_age += dt
        self.dialogue.update(dt)
        self.effects.update(dt)
        if self.scene_index != self.dialogue.index:
            self.scene_index = self.dialogue.index
            self.scene_age = 0.0

    def begin(self):
        if self.leaving or not self.dialogue.finished or self.game.game_data.get("lives", 3) == 0:
            return
        if not Campaign(self.game.game_data).unlocked(self.chapter):
            return
        self.leaving = True
        prepare_enemies(self.game.team_manager, self.chapter)
        from screens.battle_arena import BattleArena
        self.game.change_screen(BattleArena)

    def handle_event(self, event):
        if self.leaving:
            return
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN):
            if self.dialogue.finished:
                self.begin()
            else:
                self.dialogue.advance()
            return
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        if self.back.collidepoint(event.pos):
            from screens.world_map import WorldMap
            self.game.change_screen(WorldMap)
        elif self.skip.collidepoint(event.pos):
            self.dialogue.skip()
        elif self.next.collidepoint(event.pos):
            if self.dialogue.finished:
                self.begin()
            else:
                self.dialogue.advance()
        else:
            return
        self.game.audio.play_sound('click')

    def draw(self, screen):
        w, h = SCREEN_WIDTH, SCREEN_HEIGHT
        screen.fill((15, 23, 36))
        if self.background is not None:
            bw, bh = self.background.get_size()
            zoom = 1.02 + 0.065 * (1 - math.exp(-self.age / 8))
            scale = max(w / bw, h / bh) * zoom
            size = (round(bw * scale), round(bh * scale))
            if size != self.cached_size:
                self.scaled = pygame.transform.smoothscale(self.background, size)
                self.cached_size = size
            x = (w - size[0]) // 2 + round((size[0]-w) * 0.2 * math.sin(self.age / 8))
            screen.blit(self.scaled, (x, (h-size[1])//2))
        screen.blit(self.shade, (0, 0))
        self.effects.draw(screen)
        gold = (220, 185, 115)
        pale = (235, 231, 220)
        def text(value, font, color, pos, center=False):
            image = font.render(value, True, color)
            screen.blit(image, image.get_rect(center=pos) if center else pos)
        def wrap(value, font, width):
            lines, line = [], ''
            for word in value.split():
                candidate = (line + ' ' + word).strip()
                if line and font.size(candidate)[0] > width:
                    lines.append(line)
                    line = word
                else:
                    line = candidate
            if line:
                lines.append(line)
            return lines
        pygame.draw.rect(screen, (8, 9, 14), (0, 0, w, 100))
        pygame.draw.rect(screen, (8, 9, 14), (0, 610, w, h-610))
        text(f'CHAPTER {self.chapter}', self.small, gold, (w//2, 23), True)
        text(Campaign.CHAPTERS[self.chapter-1], self.title, gold, (w//2, 59), True)
        config = chapter_balance(self.chapter)
        text(f'Enemy Lv. {config.level}  |  Victory: {config.gold} Gold / {config.xp} XP', self.small, pale, (w//2, 87), True)
        d = self.dialogue
        panel = pygame.Surface((w-100, 205), pygame.SRCALPHA)
        panel.fill((9, 12, 22, 225))
        pygame.draw.rect(panel, gold, panel.get_rect(), 2, border_radius=8)
        screen.blit(panel, (50, 395))
        text('MISSION  /  ' + d.objective, self.small, gold, (75, 410))
        pygame.draw.line(screen, (125, 103, 66), (75, 440), (w-75, 440))
        text('Quest ready' if d.finished else d.speaker, self.font, gold, (75, 452))
        value = 'Your hero is ready. Begin the quest when you are prepared.' if d.finished else d.shown
        for i, line in enumerate(wrap(value, self.font, w-150)):
            text(line, self.font, tuple(round(c*(0.45+0.55*min(1,self.scene_age/0.35))) for c in pale), (75, 490+i*30))
        text('READY' if d.finished else f'Dialogue {d.index+1}/{len(d.lines)}', self.small, gold, (w//2, 580), True)
        mouse = pygame.mouse.get_pos()
        for rect, label in [(self.back, 'WORLD MAP'), (self.skip, 'SKIP DIALOGUE'), (self.next, 'BEGIN QUEST' if d.finished else 'NEXT DIALOGUE')]:
            pygame.draw.rect(screen, (65, 49, 30) if rect.collidepoint(mouse) else (25, 25, 35), rect, border_radius=6)
            pygame.draw.rect(screen, gold, rect, 2, border_radius=6)
            text(label, self.small, gold, rect.center, True)
        text('SPACE / ENTER to continue', self.small, pale, (w//2, 699), True)
        alpha = max(0, round(255 * (1-self.age/0.85)))
        if alpha:
            self.fade.set_alpha(alpha)
            screen.blit(self.fade, (0, 0))