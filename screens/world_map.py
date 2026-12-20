import pygame
import math
import random
from combat.campaign_records import CampaignRecords
from combat.campaign import Campaign
from combat.chapter_balance import chapter_balance
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, BACKGROUND_DIR
from ui.fonts import load_font


class WorldMap:
    def __init__(self, game):
        self.game = game
        self.campaign = Campaign(game.game_data)
        self.title = load_font('Cinzel-Bold.ttf', 32)
        self.font = load_font('Cinzel-Bold.ttf', 20)
        self.small = pygame.font.Font(None, 23)
        self.marker_font = pygame.font.Font(None, 19)
        self.status_font = pygame.font.Font(None, 17)
        self.points = [(140, 475), (380, 330), (640, 285), (900, 410), (1140, 275)]
        try:
            image = pygame.image.load(str(BACKGROUND_DIR / 'world_map.jpg')).convert()
            self.background = pygame.transform.smoothscale(image, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except (OSError, pygame.error):
            self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.background.fill((15, 23, 36))
        self.shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.shade.fill((5, 10, 20, 45))
        pygame.draw.rect(self.shade, (5, 10, 20, 205), (0, 0, SCREEN_WIDTH, 185))
        pygame.draw.rect(self.shade, (5, 10, 20, 205), (0, 555, SCREEN_WIDTH, 165))
        self.back = pygame.Rect(35, 635, 200, 48)
        self.records_button = pygame.Rect(990, 635, 255, 48)
        self.shop_button = pygame.Rect(275, 635, 250, 48)
        self.equipment_button = pygame.Rect(570, 635, 300, 48)
        self.save_button = pygame.Rect(35, 195, 200, 42)
        self.load_button = pygame.Rect(255, 195, 200, 42)
        self.message = 'Select a location to travel.'
        self.age = 0.0
        self.progress = 0.0
        self.particles = [(random.randrange(1280), random.randrange(190, 550), random.uniform(8, 22)) for _ in range(28)]
        self.save_button = pygame.Rect(35, 125, 160, 40)
        self.load_button = pygame.Rect(205, 125, 160, 40)
        self.shade.fill((5, 10, 20, 25))
        pygame.draw.rect(self.shade, (5, 10, 20, 220), (0, 0, SCREEN_WIDTH, 185))
        pygame.draw.rect(self.shade, (5, 10, 20, 225), (0, 555, SCREEN_WIDTH, 165))

    def update(self, dt):
        self.age += max(0, dt)
        target = len(self.campaign.completed) / 5
        self.progress += (target - self.progress) * min(1, dt * 5)

    def handle_event(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        if self.save_button.collidepoint(event.pos):
            from screens.save_slots import SaveSlots
            self.game.change_screen(lambda game: SaveSlots(game, 'save'))
            return
        if self.load_button.collidepoint(event.pos):
            from screens.save_slots import SaveSlots
            self.game.change_screen(lambda game: SaveSlots(game, 'load'))
            return
        if self.equipment_button.collidepoint(event.pos):
            from screens.equipment_screen import EquipmentScreen
            self.game.change_screen(EquipmentScreen)
            return
        if self.shop_button.collidepoint(event.pos):
            from screens.shop_screen import ShopScreen
            self.game.change_screen(ShopScreen)
            return
        if self.records_button.collidepoint(event.pos):
            from screens.campaign_progress import CampaignProgress
            self.game.change_screen(CampaignProgress)
            return
        if self.back.collidepoint(event.pos):
            from screens.main_menu import MainMenu
            self.game.change_screen(MainMenu)
            return
        for chapter, (x, y) in enumerate(self.points, 1):
            if pygame.Rect(x-92, y-30, 184, 94).collidepoint(event.pos):
                if self.game.game_data.get("lives", 3) <= 0:
                    self.message = "GAME OVER - Start a New Game."
                    return
                if not self.campaign.unlocked(chapter):
                    self.message = 'Complete the previous chapter first.'
                    return
                self.game.game_data['active_chapter'] = chapter
                from screens.story_dialogue import StoryDialogue
                self.game.audio.play_sound('click')
                self.game.change_screen(StoryDialogue)
                return

    def text(self, screen, text, font, color, pos):
        image = font.render(text, True, color)
        screen.blit(image, image.get_rect(center=pos))

    def button(self, screen, rect, label):
        hover = rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, (64, 52, 38) if hover else (19, 29, 45), rect, border_radius=6)
        pygame.draw.rect(screen, (255, 220, 150) if hover else (175, 143, 86), rect, 2, border_radius=6)
        self.text(screen, label, self.font, (235, 211, 164), rect.center)

    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        screen.blit(self.shade, (0, 0))
        gold = (224, 189, 118)
        muted = (140, 150, 165)
        data = self.game.game_data
        lives = data.get('lives', 3)
        mouse = pygame.mouse.get_pos()
        self.text(screen, 'THE SHADOW KINGDOM', self.title, gold, (640, 42))
        self.text(screen, 'CAMPAIGN / THE ROAD TO DARKNESS', self.font, gold, (640, 83))
        self.text(screen, f"{len(self.campaign.completed)}/5 CLEARED", self.small, gold, (640, 125))
        pygame.draw.rect(screen, (38, 48, 65), (440, 145, 400, 10), border_radius=5)
        if self.progress > 0.003:
            pygame.draw.rect(screen, gold, (440, 145, int(400*self.progress), 10), border_radius=5)
        self.text(screen, f"GOLD: {data.get('gold', 0):,}", self.font, gold, (1100, 110))
        for i in range(3):
            x, y = 1000 + i*28, 145
            color = (237, 76, 106) if i < lives else (65, 76, 95)
            pygame.draw.circle(screen, color, (x-5,y-4), 7)
            pygame.draw.circle(screen, color, (x+5,y-4), 7)
            pygame.draw.polygon(screen, color, [(x-12,y-2),(x+12,y-2),(x,y+12)])
        self.text(screen, f'{lives}/3 LIVES', self.small, gold, (1140,145))
        if getattr(self.game, 'particles_enabled', True):
            for x,y,speed in self.particles:
                pygame.draw.circle(screen, (194, 174, 126), (int((x+self.age*speed*.4)%1280), int(190+(y-190-self.age*speed)%360)), 1)
        for i, (a,b) in enumerate(zip(self.points, self.points[1:]), 2):
            color = gold if self.campaign.unlocked(i) else (82, 88, 100)
            pygame.draw.line(screen, (20,25,35), a,b, 6)
            pygame.draw.line(screen, color, a,b, 2)
            if self.campaign.unlocked(i):
                t = (self.age*.35)%1
                pygame.draw.circle(screen, (255,236,180), (int(a[0]+(b[0]-a[0])*t),int(a[1]+(b[1]-a[1])*t)), 4)
        hovered = None
        for chapter, ((x,y),name) in enumerate(zip(self.points,self.campaign.CHAPTERS),1):
            available = self.campaign.unlocked(chapter)
            completed = chapter in self.campaign.completed
            color = (112,220,164) if completed else gold if available else muted
            hit = pygame.Rect(x-92,y-30,184,94)
            hover = hit.collidepoint(mouse)
            if hover: hovered = chapter
            if available and not completed and lives > 0:
                pygame.draw.circle(screen, color, (x,y), int(27+4*math.sin(self.age*3)), 1)
            pygame.draw.circle(screen, (12,21,35), (x,y), 23)
            pygame.draw.circle(screen, color, (x,y), 23, 3 if hover else 2)
            self.text(screen, str(chapter), self.font, color, (x,y))
            rect = pygame.Rect(x-92,y+28,184,36)
            pygame.draw.rect(screen, (15,24,38), rect, border_radius=5)
            pygame.draw.rect(screen, color, rect, 1, border_radius=5)
            self.text(screen, name, self.marker_font, color, (x,y+38))
            self.text(screen, 'CLEARED' if completed else 'AVAILABLE' if available else 'LOCKED', self.status_font, color, (x,y+54))
        if lives <= 0:
            message = 'GAME OVER - Start a New Game.'
        elif hovered:
            config = chapter_balance(hovered)
            message = f'CHAPTER {hovered} | Enemy Lv. {config.level} | {config.difficulty} | Reward: {config.gold} Gold / {config.xp} XP'
        else:
            message = self.message
        self.text(screen, message, self.small, gold, (640,590))
        for rect,label in ((self.back,'MAIN MENU'),(self.shop_button,'MERCHANT'),(self.equipment_button,'EQUIPMENT'),(self.records_button,'CAMPAIGN RECORDS'),(self.save_button,'SAVE GAME'),(self.load_button,'LOAD GAME')):
            self.button(screen,rect,label)