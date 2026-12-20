import math
import pygame
from settings import BASE_DIR, SCREEN_WIDTH, SCREEN_HEIGHT
from core.asset_manager import AssetManager
from core.save_manager import auto_save
from combat.equipment import Equipment, SLOTS
from combat.progression import Progression
from data.character_data import CHARACTER_CLASSES
from data.shop_data import ITEMS, RARITIES, RARITY_COLORS
from ui.fonts import load_font

class EquipmentScreen:
    GOLD = (224,190,120)
    WHITE = (225,230,240)
    MUTED = (145,155,175)
    STATS = [('hp','HP'),('mana','MP'),('attack','ATK'),('defense','DEF'),('speed','SPD')]

    def __init__(self, game):
        self.game = game
        self.team = game.team_manager.player_team
        self.engine = Equipment(game.game_data,self.team)
        self.hero = self.team[0] if self.team else None
        self.keys = list(ITEMS)
        self.selected = self.keys[0]
        self.age = self.flash = 0.0
        self.message = 'Select an item to preview its stat changes.'
        self.title = load_font('Cinzel-Bold.ttf',32)
        self.heading = load_font('Cinzel-Bold.ttf',20)
        self.font = pygame.font.Font(None,25)
        self.small = pygame.font.Font(None,21)
        self.back = pygame.Rect(30,650,205,46)
        self.equip_button = pygame.Rect(1000,650,245,46)
        self.rows = [pygame.Rect(820,145+i*105,425,94) for i in range(len(self.keys))]
        self.slots = [pygame.Rect(30,150+i*135,340,120) for i in range(3)]
        self.remove = [pygame.Rect(r.right-115,r.bottom-38,105,30) for r in self.slots]
        self.background = pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT)).convert()
        self.background.fill((12,18,30))
        try:
            self.background = pygame.transform.smoothscale(pygame.image.load(str(BASE_DIR/'assets/backgrounds/menu_cinematic.jpg')).convert(),self.background.get_size())
        except (OSError,pygame.error): pass
        shade = pygame.Surface(self.background.get_size(),pygame.SRCALPHA); shade.fill((5,9,18,165)); self.background.blit(shade,(0,0))
        self.icons = {}
        for key in self.keys:
            try:
                self.icons[key] = pygame.transform.smoothscale(pygame.image.load(str(BASE_DIR/'assets/items'/f'{key}.jpg')).convert(),(64,64))
            except (OSError,pygame.error): pass
        self.art = None
        if self.hero:
            cls = self.hero['class_type']
            try: image = pygame.image.load(str(BASE_DIR/'assets/characters'/cls/'idle.png')).convert_alpha()
            except (OSError,pygame.error): image = AssetManager().load_character(cls)
            bounds = image.get_bounding_rect(min_alpha=12)
            if bounds.width and bounds.height: image = image.subsurface(bounds).copy()
            scale = min(390/image.get_width(),330/image.get_height())
            self.art = pygame.transform.smoothscale(image,(max(1,round(image.get_width()*scale)),max(1,round(image.get_height()*scale))))
        self.glow = pygame.Surface((400,400),pygame.SRCALPHA)
        color = CHARACTER_CLASSES[self.hero['class_type']]['color'] if self.hero else self.GOLD
        for r in range(195,0,-5): pygame.draw.circle(self.glow,(*color[:3],int(70*(1-r/200)**2)),(200,200),r)

    def update(self,dt):
        self.age += max(0,dt); self.flash = max(0,self.flash-dt)

    def leave(self):
        from screens.world_map import WorldMap
        self.game.audio.play_sound('click'); self.game.change_screen(WorldMap)

    def can_equip(self):
        return bool(self.hero and self.engine.available(self.selected)>0 and self.hero.get('equipment',{}).get(ITEMS[self.selected][2])!=self.selected)

    def change(self,slot=None):
        if not self.hero: return
        ok,self.message = self.engine.unequip(self.hero,slot) if slot else self.engine.equip(self.hero,self.selected)
        if ok:
            self.flash=0.8; self.message += ' | '+auto_save(self.game)
        self.game.audio.play_sound('click')

    def handle_event(self,event):
        if event.type==pygame.KEYDOWN and event.key==pygame.K_ESCAPE: self.leave(); return
        if event.type!=pygame.MOUSEBUTTONDOWN or event.button!=1: return
        if self.back.collidepoint(event.pos): self.leave(); return
        for key,r in zip(self.keys,self.rows):
            if r.collidepoint(event.pos): self.selected=key; self.game.audio.play_sound('click'); return
        for slot,r in zip(SLOTS,self.remove):
            if r.collidepoint(event.pos): self.change(slot); return
        if self.equip_button.collidepoint(event.pos): self.change()

    def text(self,s,value,pos,font=None,color=None,left=False):
        img=(font or self.font).render(str(value),True,color or self.WHITE)
        s.blit(img,img.get_rect(midleft=pos) if left else img.get_rect(center=pos))

    def panel(self,s,r,color=None,alpha=220):
        p=pygame.Surface(r.size,pygame.SRCALPHA); pygame.draw.rect(p,(12,20,34,alpha),p.get_rect(),border_radius=9); s.blit(p,r)
        pygame.draw.rect(s,color or self.GOLD,r,2,border_radius=9)

    def button(self,s,r,label,enabled=True):
        c=self.GOLD if enabled else self.MUTED
        pygame.draw.rect(s,(65,54,43) if enabled and r.collidepoint(pygame.mouse.get_pos()) else (27,37,54),r,border_radius=5)
        pygame.draw.rect(s,c,r,1,border_radius=5); self.text(s,label,r.center,self.small,c)

    def icon(self,s,key,pos):
        if key in self.icons: s.blit(self.icons[key],pos)
        else:
            r=pygame.Rect(pos,(64,64)); self.panel(s,r,self.GOLD); self.text(s,'?' if key else '-',r.center,self.heading,self.GOLD)

    def stats(self):
        base=Progression.scaled_stats(CHARACTER_CLASSES[self.hero['class_type']],self.hero['level'])
        current=Equipment.apply_stats(self.hero,base)
        preview=dict(self.hero); preview['equipment']=dict(self.hero.get('equipment',{}))
        if self.can_equip(): preview['equipment'][ITEMS[self.selected][2]]=self.selected
        return current,Equipment.apply_stats(preview,base)

    def draw(self,s):
        s.blit(self.background,(0,0)); self.text(s,'CHARACTER EQUIPMENT',(640,42),self.title,self.GOLD)
        self.text(s,'ARM YOUR HERO / PREPARE FOR BATTLE',(640,80),self.small)
        self.text(s,f"GOLD: {self.game.game_data.get('gold',0)}",(1120,80),self.font,self.GOLD)
        self.text(s,'EQUIPPED SLOTS',(200,120),self.heading,self.GOLD); self.text(s,'INVENTORY',(1032,120),self.heading,self.GOLD)
        slots=self.hero.get('equipment',{}) if self.hero else {}
        for slot,r,remove in zip(SLOTS,self.slots,self.remove):
            key=slots.get(slot); self.panel(s,r); self.icon(s,key,(r.x+12,r.y+40))
            self.text(s,slot.upper(),(r.x+12,r.y+20),self.small,self.GOLD,True)
            self.text(s,ITEMS[key][0] if key else 'Empty slot',(r.x+88,r.y+53),self.font,self.WHITE,True)
            if key: self.text(s,ITEMS[key][3],(r.x+88,r.y+78),self.small,RARITY_COLORS[RARITIES[key]],True)
            self.button(s,remove,'UNEQUIP',bool(key))
        for key,r in zip(self.keys,self.rows):
            name,_,slot,bonus=ITEMS[key]; c=RARITY_COLORS[RARITIES[key]]; self.panel(s,r,c if key==self.selected else (65,78,98))
            self.icon(s,key,(r.x+12,r.y+15)); self.text(s,name,(r.x+88,r.y+21),self.font,c,True)
            self.text(s,f'{RARITIES[key]} | {bonus}',(r.x+88,r.y+46),self.small,self.WHITE,True)
            owned=self.game.game_data.get('equipment_inventory',{}).get(key,0)
            self.text(s,f'Owned: {owned}   Available: {self.engine.available(key)}',(r.x+88,r.y+70),self.small,self.MUTED,True)
        if self.hero:
            self.text(s,f"{self.hero['name']} | LV {self.hero['level']}",(595,120),self.heading,self.GOLD)
            self.glow.set_alpha(round(190+50*math.sin(self.age*2))); s.blit(self.glow,(395,105))
            pygame.draw.ellipse(s,(110,95,65),(465,448,260,24),2)
            if self.art: s.blit(self.art,self.art.get_rect(midbottom=(595,460)))
            current,preview=self.stats(); self.panel(s,pygame.Rect(390,480,410,135))
            self.text(s,'CURRENT / PREVIEW',(595,496),self.small,self.GOLD)
            for i,(key,label) in enumerate(self.STATS):
                y=519+i*19; delta=preview[key]-current[key]
                self.text(s,label,(410,y),self.small,self.WHITE,True); self.text(s,current[key],(535,y),self.small)
                self.text(s,f'{preview[key]} ({delta:+d})' if delta else str(preview[key]),(700,y),self.small,(100,220,155) if delta>0 else (240,115,115) if delta<0 else self.WHITE)
        self.text(s,self.message,(640,630),self.small,(120,235,170) if self.flash else self.WHITE)
        self.button(s,self.back,'WORLD MAP'); self.button(s,self.equip_button,'EQUIP SELECTED',self.can_equip())