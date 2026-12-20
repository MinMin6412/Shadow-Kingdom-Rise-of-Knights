import math
import pygame
from settings import BASE_DIR, SCREEN_WIDTH, SCREEN_HEIGHT
from core.save_manager import auto_save
from combat.shop import Shop
from data.shop_data import ITEMS, RARITIES, RARITY_COLORS
from ui.fonts import load_font

SHOP_ITEMS = {k:v for k,v in ITEMS.items() if v[1] is not None}

class ShopScreen:
    GOLD = (224,190,120)
    def __init__(self, game):
        self.game = game
        self.shop = Shop(game.game_data)
        self.title = load_font('Cinzel-Bold.ttf', 34)
        self.heading = load_font('Cinzel-Bold.ttf', 22)
        self.font = pygame.font.Font(None, 26)
        self.small = pygame.font.Font(None, 21)
        self.message = 'Welcome, hero. Choose your equipment.'
        self.keys = list(SHOP_ITEMS)
        self.selected = self.keys[0]
        self.rows = [pygame.Rect(635, 145+i*135, 600, 120) for i in range(len(self.keys))]
        self.buttons = [pygame.Rect(r.right-160,r.y+65,145,40) for r in self.rows]
        self.back = pygame.Rect(35, 645, 220, 48)
        self.age = self.flash = 0.0
        self.success = None
        self.background = self.load(BASE_DIR/'assets/backgrounds/merchant.jpg',(SCREEN_WIDTH,SCREEN_HEIGHT))
        self.icons = {k:self.load(BASE_DIR/'assets/items'/f'{k}.jpg',(96,96)) for k in self.keys}
    def load(self,path,size):
        try:
            return pygame.transform.smoothscale(pygame.image.load(str(path)).convert(),size)
        except (OSError,pygame.error):
            s=pygame.Surface(size); s.fill((28,35,48)); return s
    def update(self,dt):
        self.age += max(0,dt)
        self.flash = max(0,self.flash-dt)
    def handle_event(self,event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.leave(); return
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1: return
        if self.back.collidepoint(event.pos): self.leave(); return
        for key,row,button in zip(self.keys,self.rows,self.buttons):
            if row.collidepoint(event.pos):
                self.selected=key
                if button.collidepoint(event.pos):
                    self.success,self.message=self.shop.buy(key)
                    self.flash=1.0
                    if self.success: self.message += ' | '+auto_save(self.game)
                self.game.audio.play_sound('click')
                return
    def leave(self):
        from screens.world_map import WorldMap
        self.game.audio.play_sound('click')
        self.game.change_screen(WorldMap)
    def text(self,screen,value,pos,font=None,color=None,left=False):
        image=(font or self.font).render(str(value),True,color or self.GOLD)
        screen.blit(image,image.get_rect(midleft=pos) if left else image.get_rect(center=pos))
    def panel(self,screen,rect,border,alpha=220):
        s=pygame.Surface(rect.size,pygame.SRCALPHA)
        pygame.draw.rect(s,(12,17,26,alpha),s.get_rect(),border_radius=9)
        screen.blit(s,rect); pygame.draw.rect(screen,border,rect,2,border_radius=9)
    def draw(self,screen):
        screen.blit(self.background,(0,0))
        self.panel(screen,pygame.Rect(25,20,1230,95),self.GOLD,205)
        self.text(screen,'KINGDOM MERCHANT',(640,49),self.title)
        self.text(screen,'WEAPONS  /  ARMOR  /  ACCESSORIES',(640,87),self.small)
        balance=self.game.game_data.get('gold',0)
        self.text(screen,f'GOLD: {balance:,}',(1110,85),self.heading)
        bag=self.game.game_data.get('equipment_inventory',{})
        mouse=pygame.mouse.get_pos()
        for key,row,button in zip(self.keys,self.rows,self.buttons):
            name,price,slot,bonus=SHOP_ITEMS[key]
            rarity=RARITIES[key]; color=RARITY_COLORS[rarity]
            active=key==self.selected or row.collidepoint(mouse)
            self.panel(screen,row,self.GOLD if active else color,235 if active else 205)
            if key==self.selected and self.flash>0:
                glow=(110,230,155) if self.success else (235,100,100)
                pygame.draw.rect(screen,glow,row,3+int(self.flash*3),border_radius=9)
            icon=self.icons[key]; ir=icon.get_rect(midleft=(row.x+12,row.centery))
            screen.blit(icon,ir); pygame.draw.rect(screen,color,ir,2,border_radius=5)
            x=row.x+124
            self.text(screen,name,(x,row.y+24),self.heading,left=True)
            self.text(screen,f'{rarity} / {slot.title()}',(x,row.y+52),self.small,color,left=True)
            self.text(screen,bonus,(x,row.y+80),self.font,(235,235,240),left=True)
            self.text(screen,f'Owned: {bag.get(key,0)}',(x,row.y+103),self.small,left=True)
            bc=self.GOLD if balance>=price else (150,145,140)
            self.panel(screen,button,bc,245 if button.collidepoint(mouse) else 200)
            self.text(screen,f'BUY {price} G',button.center,self.small,bc)
        self.panel(screen,pygame.Rect(35,555,1200,72),self.GOLD)
        color=(125,230,165) if self.success else (245,145,135) if self.success is False else self.GOLD
        self.text(screen,self.message,(635,591),self.font,color)
        self.panel(screen,self.back,self.GOLD,240 if self.back.collidepoint(mouse) else 205)
        self.text(screen,'WORLD MAP',self.back.center,self.heading)
        self.text(screen,'Equip purchased items from the Equipment screen.',(790,669),self.small)