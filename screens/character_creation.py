import math
import pygame
from settings import BASE_DIR, SCREEN_WIDTH, SCREEN_HEIGHT
from core.asset_manager import AssetManager
from data.character_data import CHARACTER_CLASSES
from ui.fonts import load_font


class CharacterCreation:
    GOLD = (218, 183, 112)
    STATS = (('hp','HP',220), ('mana','MP',150), ('attack','ATK',50), ('defense','DEF',40), ('speed','SPD',40))

    def __init__(self, game):
        self.game = game
        self.class_type = game.game_data['selected_class']
        self.data = CHARACTER_CLASSES[self.class_type]
        self.player_name = ''
        self.input_active = True
        self.age = 0.0
        self.message = 'Every legend begins with a name.'
        self.title = load_font('Cinzel-Bold.ttf', 36)
        self.heading = load_font('Cinzel-Bold.ttf', 27)
        self.button_font = load_font('Cinzel-Bold.ttf', 19)
        self.small = pygame.font.Font(None, 25)
        self.tiny = pygame.font.Font(None, 21)
        self.input_rect = pygame.Rect(680, 493, 530, 52)
        self.back_rect = pygame.Rect(35, 646, 180, 48)
        self.confirm_rect = pygame.Rect(900, 646, 345, 48)
        self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
        self.background.fill((12,16,25))
        try:
            bg = pygame.image.load(str(BASE_DIR/'assets'/'backgrounds'/'menu_cinematic.jpg')).convert()
            self.background = pygame.transform.smoothscale(bg, self.background.get_size())
        except (OSError, pygame.error):
            pass
        shade = pygame.Surface(self.background.get_size(), pygame.SRCALPHA)
        shade.fill((5,9,17,165))
        self.background.blit(shade,(0,0))
        try:
            image = pygame.image.load(str(BASE_DIR/'assets'/'characters'/self.class_type/'idle.png')).convert_alpha()
        except (OSError, pygame.error):
            image = AssetManager().load_character(self.class_type)
        bounds = image.get_bounding_rect(min_alpha=12)
        if bounds.width and bounds.height:
            image = image.subsurface(bounds).copy()
        self.artwork = self.fit(image, 540, 480)
        self.glow = pygame.Surface((540,540),pygame.SRCALPHA)
        for r in range(260,0,-8):
            pygame.draw.circle(self.glow,(*self.data['color'],int(75*(1-r/270)**2)),(270,270),r)

    def is_valid_name(self):
        return 3 <= len(self.player_name.strip()) <= 20

    def create_hero(self):
        if not self.is_valid_name():
            self.message = 'Name must contain 3-20 characters.'
            return
        if self.game.transition.active:
            return
        name = self.player_name.strip()
        self.game.team_manager.reset()
        self.game.team_manager.set_main_hero(name,self.class_type)
        self.game.game_data.update(player_name=name,level=1,lives=3)
        self.game.audio.play_sound('click')
        from screens.world_map import WorldMap
        self.game.change_screen(WorldMap)

    def back(self):
        self.game.audio.play_sound('click')
        from screens.character_selection import CharacterSelection
        self.game.change_screen(CharacterSelection)

    def handle_event(self,event):
        if self.game.transition.active:
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                self.back()
            elif self.confirm_rect.collidepoint(event.pos):
                self.create_hero()
            else:
                self.input_active = self.input_rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.back()
            elif event.key in (pygame.K_RETURN,pygame.K_KP_ENTER):
                self.create_hero()
            elif self.input_active:
                if event.key == pygame.K_BACKSPACE:
                    self.player_name = self.player_name[:-1]
                elif event.unicode.isprintable() and len(self.player_name)<20:
                    self.player_name += event.unicode[:20-len(self.player_name)]
                self.message = 'Every legend begins with a name.'

    def update(self,dt):
        self.age += max(0,min(dt,.1))

    @staticmethod
    def fit(image, w, h):
        scale = min(w/image.get_width(), h/image.get_height())
        return pygame.transform.smoothscale(image, (max(1,round(image.get_width()*scale)), max(1,round(image.get_height()*scale))))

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

    def draw(self,screen):
        screen.blit(self.background,(0,0))
        color = self.data['color']
        self.text(screen,'CREATE YOUR HERO',self.title,self.GOLD,(640,48),True)
        self.text(screen,'YOUR LEGEND BEGINS HERE',self.tiny,(205,205,215),(640,88),True)
        screen.blit(self.glow,(40,90))
        pygame.draw.ellipse(screen,(35,35,45),(90,566,440,44))
        pygame.draw.ellipse(screen,color,(90,566,440,44),2)
        if getattr(self.game,'particles_enabled',True):
            for i in range(32):
                x=310+math.sin(i*2.4+self.age*.45)*(90+i%7*23)
                y=570-((i*47+self.age*(18+i%5*6))%425)
                pygame.draw.circle(screen,color,(int(x),int(y)),1+i%2)
        # Align the visible foot area, not the full cape/weapon silhouette.
        foot_ratio = {'warrior': 0.634, 'tanker': 0.487,
                       'assassin': 0.693, 'mage': 0.568}.get(self.class_type, 0.5)
        foot_x = round(self.artwork.get_width() * foot_ratio)
        screen.blit(self.artwork, (310 - foot_x, 588 - self.artwork.get_height()))
        self.panel(screen,pygame.Rect(650,120,595,500),self.GOLD)
        self.text(screen,self.data['name'].upper(),self.heading,color,(947,151),True)
        self.text(screen,self.data['title'],self.small,(225,220,207),(947,184),True)
        for i,(stat,label,maximum) in enumerate(self.STATS):
            y=216+i*33
            self.text(screen,label,self.small,(225,225,230),(680,y))
            self.text(screen,self.data[stat],self.small,(225,225,230),(1170,y))
            rect=pygame.Rect(750,y+4,390,12)
            pygame.draw.rect(screen,(48,52,65),rect,border_radius=5)
            pygame.draw.rect(screen,color,(rect.x,rect.y,round(rect.width*min(1,self.data[stat]/maximum)),rect.height),border_radius=5)
        self.text(screen,'SPECIAL ABILITY',self.tiny,self.GOLD,(680,390))
        self.text(screen,self.data['skill'],self.heading,color,(680,412))
        self.text(screen,'HERO NAME',self.tiny,self.GOLD,(680,469))
        self.panel(screen,self.input_rect,self.GOLD if self.input_active else (90,95,105),self.input_active)
        old=screen.get_clip()
        screen.set_clip(self.input_rect.inflate(-18,-8))
        value=self.player_name or 'Enter hero name...'
        width=self.small.size(self.player_name)[0]
        x=self.input_rect.x+12-max(0,width-self.input_rect.width+28)
        self.text(screen,value,self.small,(240,240,245) if self.player_name else (145,150,165),(x,self.input_rect.y+16))
        if self.input_active and int(self.age*2)%2==0:
            pygame.draw.line(screen,self.GOLD,(x+width,self.input_rect.y+12),(x+width,self.input_rect.bottom-12),2)
        screen.set_clip(old)
        for i in range(3):
            x=690+i*35; y=568
            pygame.draw.circle(screen,(240,85,110),(x-6,y),8)
            pygame.draw.circle(screen,(240,85,110),(x+6,y),8)
            pygame.draw.polygon(screen,(240,85,110),[(x-14,y),(x+14,y),(x,y+18)])
        self.text(screen,'3 LIVES / ENTIRE CAMPAIGN',self.small,self.GOLD,(810,562))
        self.text(screen,self.message,self.small,self.GOLD,(640,670),True)
        self.draw_button(screen,self.back_rect,'BACK')
        self.draw_button(screen,self.confirm_rect,'BEGIN YOUR JOURNEY',self.is_valid_name())