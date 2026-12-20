import math
import pygame
from settings import BASE_DIR, SCREEN_WIDTH, SCREEN_HEIGHT
from core.asset_manager import AssetManager
from data.character_data import CHARACTER_CLASSES
from ui.fonts import load_font


class CharacterSelection:
    CLASSES = ('warrior', 'tanker', 'assassin', 'mage')
    STATS = (('hp','HP',220), ('mana','MP',150), ('attack','ATK',50),
             ('defense','DEF',40), ('speed','SPD',40))
    GOLD = (218, 183, 112)

    def __init__(self, game):
        self.game = game
        self.assets = AssetManager()
        self.selected_class = None
        self.age = 0.0
        self.title = load_font('Cinzel-Bold.ttf', 36)
        self.heading = load_font('Cinzel-Bold.ttf', 27)
        self.button_font = load_font('Cinzel-Bold.ttf', 19)
        self.small = pygame.font.Font(None, 25)
        self.tiny = pygame.font.Font(None, 21)
        self.cards = [pygame.Rect(35, 135+i*112, 275, 96) for i in range(4)]
        self.back_rect = pygame.Rect(35, 646, 180, 48)
        self.confirm_rect = pygame.Rect(950, 646, 295, 48)
        self.images = {}
        self.thumbs = {}
        for key in self.CLASSES:
            path = BASE_DIR / 'assets' / 'characters' / key / 'idle.png'
            try:
                image = pygame.image.load(str(path)).convert_alpha()
            except (OSError, pygame.error):
                image = self.assets.load_character(key)
            bounds = image.get_bounding_rect(min_alpha=12)
            if bounds.width and bounds.height:
                image = image.subsurface(bounds).copy()
            self.images[key] = self.fit(image, 470, 475)
            self.thumbs[key] = self.fit(image, 75, 80)
        self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
        self.background.fill((12, 16, 25))
        try:
            bg = pygame.image.load(str(BASE_DIR/'assets'/'backgrounds'/'menu_cinematic.jpg')).convert()
            self.background = pygame.transform.smoothscale(bg, self.background.get_size())
        except (OSError, pygame.error):
            pass
        shade = pygame.Surface(self.background.get_size(), pygame.SRCALPHA)
        shade.fill((5, 9, 17, 165))
        self.background.blit(shade, (0, 0))
        self.glows = {}
        for key in self.CLASSES:
            glow = pygame.Surface((460, 460), pygame.SRCALPHA)
            color = CHARACTER_CLASSES[key]['color']
            for r in range(220, 0, -8):
                pygame.draw.circle(glow, (*color, int(65*(1-r/230)**2)), (230,230), r)
            self.glows[key] = glow

    @staticmethod
    def fit(image, w, h):
        scale = min(w/image.get_width(), h/image.get_height())
        return pygame.transform.smoothscale(image, (max(1,round(image.get_width()*scale)), max(1,round(image.get_height()*scale))))

    def select_character(self, class_type):
        self.selected_class = class_type
        self.game.audio.play_sound('click')

    def confirm_selection(self):
        if self.selected_class is None:
            return
        self.game.game_data['selected_class'] = self.selected_class
        self.game.audio.play_sound('click')
        from screens.character_creation import CharacterCreation
        self.game.change_screen(CharacterCreation)

    def back(self):
        self.game.audio.play_sound('click')
        from screens.main_menu import MainMenu
        self.game.change_screen(MainMenu)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.back()
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.confirm_selection()
            elif event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                step = -1 if event.key in (pygame.K_UP, pygame.K_LEFT) else 1
                i = self.CLASSES.index(self.selected_class) if self.selected_class else (-1 if step == 1 else 0)
                self.select_character(self.CLASSES[(i+step)%4])
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                self.back()
            elif self.confirm_rect.collidepoint(event.pos):
                self.confirm_selection()
            else:
                for key, rect in zip(self.CLASSES, self.cards):
                    if rect.collidepoint(event.pos):
                        self.select_character(key)
                        break

    def update(self, dt):
        self.age += max(0, min(dt, 0.1))

    def text(self, screen, text, font, color, pos, center=False):
        img = font.render(str(text), True, color)
        screen.blit(img, img.get_rect(center=pos) if center else pos)

    def panel(self, screen, rect, color, active=False):
        pygame.draw.rect(screen, (19, 25, 39) if not active else (44, 39, 44), rect, border_radius=8)
        pygame.draw.rect(screen, color, rect, 2 if active else 1, border_radius=8)

    def draw_button(self, screen, rect, label, enabled=True):
        hover = enabled and rect.collidepoint(pygame.mouse.get_pos())
        color = self.GOLD if enabled else (90,95,105)
        self.panel(screen, rect, color, hover)
        self.text(screen, label, self.button_font, color, rect.center, True)

    def draw(self, screen):
        screen.blit(self.background, (0,0))
        self.text(screen, 'CHOOSE YOUR HERO', self.title, self.GOLD, (640,48), True)
        self.text(screen, 'ONE HERO  /  THREE LIVES  /  ONE KINGDOM', self.tiny, (190,195,205), (640,88), True)
        key = self.selected_class or 'warrior'
        data = CHARACTER_CLASSES[key]
        color = data['color']
        mouse = pygame.mouse.get_pos()
        for k, rect in zip(self.CLASSES, self.cards):
            d = CHARACTER_CLASSES[k]
            active = k == self.selected_class
            self.panel(screen, rect, d['color'] if active or rect.collidepoint(mouse) else (85,85,100), active)
            thumb = self.thumbs[k]
            screen.blit(thumb, thumb.get_rect(center=(rect.x+48,rect.centery)))
            self.text(screen,d['name'].upper(),self.button_font,d['color'],(rect.x+92,rect.y+22))
            self.text(screen,f"HP {d['hp']}  |  ATK {d['attack']}",self.tiny,(210,215,225),(rect.x+92,rect.y+53))
        screen.blit(self.glows[key], (335,130))
        pygame.draw.ellipse(screen, (45,42,51), (365,565,400,44))
        pygame.draw.ellipse(screen, color, (365,565,400,44), 2)
        if getattr(self.game,'particles_enabled',True):
            for i in range(32):
                x = 565 + math.sin(i*2.4+self.age*.45)* (90+i%7*23)
                y = 570 - ((i*47+self.age*(18+i%5*6))%425)
                pygame.draw.circle(screen,color,(int(x),int(y)),1+i%2)
        image = self.images[key]
        # Align the visible foot area, not the full cape/weapon silhouette.
        foot_ratio = {'warrior': 0.634, 'tanker': 0.487,
                       'assassin': 0.693, 'mage': 0.568}.get(key, 0.5)
        foot_x = round(image.get_width() * foot_ratio)
        screen.blit(image, (565 - foot_x, 587 - image.get_height()))
        self.panel(screen,pygame.Rect(820,125,425,495),self.GOLD)
        self.text(screen,data['name'].upper(),self.heading,color,(1032,158),True)
        self.text(screen,data['title'],self.small,(225,220,207),(1032,194),True)
        for i,(stat,label,maximum) in enumerate(self.STATS):
            y=233+i*46
            self.text(screen,label,self.small,(225,225,230),(845,y))
            self.text(screen,data[stat],self.small,(225,225,230),(1190,y))
            rect=pygame.Rect(905,y+4,265,12)
            pygame.draw.rect(screen,(48,52,65),rect,border_radius=5)
            pygame.draw.rect(screen,color,(rect.x,rect.y,round(rect.width*min(1,data[stat]/maximum)),rect.height),border_radius=5)
        self.text(screen,'SPECIAL ABILITY',self.tiny,self.GOLD,(845,478))
        self.text(screen,data['skill'],self.heading,color,(845,501))
        description = 'A resilient guardian with powerful defense.' if key=='tanker' else data['description']
        line=''; y=550
        for word in description.split():
            trial=(line+' '+word).strip()
            if self.small.size(trial)[0]>375 and line:
                self.text(screen,line,self.small,(220,220,230),(845,y)); y+=25; line=word
            else:
                line=trial
        if line:
            self.text(screen,line,self.small,(220,220,230),(845,y))
        self.draw_button(screen,self.back_rect,'BACK')
        self.draw_button(screen,self.confirm_rect,'CONFIRM SELECTION',self.selected_class is not None)
        self.text(screen,'Select a class to begin' if self.selected_class is None else 'Press ENTER to continue',self.small,self.GOLD,(640,670),True)
        if getattr(self.game,'show_fps',False):
            self.text(screen,f'FPS: {self.game.clock.get_fps():.1f}',self.tiny,(100,255,150),(1160,12))