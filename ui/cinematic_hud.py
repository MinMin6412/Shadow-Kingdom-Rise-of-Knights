"""Visual-only HUD; existing Button objects retain their click rectangles."""
import math
import pygame

GOLD = (211, 174, 101)
IVORY = (246, 231, 202)

class CinematicHUD:
    def __init__(self, artworks, name_font, small_font, button_font):
        self.name_font, self.small_font, self.button_font = name_font, small_font, button_font
        self.portraits = {}
        for key, art in artworks.items():
            w, h = art.get_size()
            crop = art.subsurface((0, 0, w, max(1, int(h * .48))))
            scale = min(76 / crop.get_width(), 82 / crop.get_height())
            self.portraits[key] = pygame.transform.smoothscale(crop, (max(1, round(crop.get_width()*scale)), max(1, round(crop.get_height()*scale))))

    def panel(self, screen, rect, border=GOLD):
        rect = pygame.Rect(rect)
        layer = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(layer, (12, 15, 23, 242), layer.get_rect(), border_radius=8)
        pygame.draw.rect(layer, (*border, 255), layer.get_rect(), 2, border_radius=8)
        pygame.draw.rect(layer, (90, 70, 43, 255), layer.get_rect().inflate(-8,-8), 1, border_radius=5)
        screen.blit(layer, rect)

    def text(self, screen, value, font, pos, color=IVORY, max_width=None):
        img = font.render(str(value), True, color)
        if max_width and img.get_width() > max_width:
            img = pygame.transform.smoothscale(img, (max_width, img.get_height()))
        screen.blit(img, img.get_rect(center=pos))

    def bar(self, screen, rect, value, maximum, color, label):
        r = pygame.Rect(rect)
        pygame.draw.rect(screen, (35, 31, 39), r, border_radius=3)
        width = round((r.width-4)*max(0,min(1,value/max(1,maximum))))
        if width:
            pygame.draw.rect(screen,color,(r.x+2,r.y+2,width,r.height-4),border_radius=2)
            pygame.draw.line(screen,tuple(min(255,c+45) for c in color),(r.x+2,r.y+2),(r.x+1+width,r.y+2))
        pygame.draw.rect(screen,(145,116,73),r,1,border_radius=3)
        self.text(screen,label,self.small_font,r.center)

    def fighter(self, screen, f, x, lives, xp_max):
        player = f['side']=='player'
        border = GOLD if player else (190,94,100)
        self.panel(screen,(x,65,340,106),border)
        portrait = self.portraits.get((f['class_type'],f['side']))
        pr = pygame.Rect(x+9,74,80,88)
        pygame.draw.rect(screen,(32,29,40),pr,border_radius=5)
        if portrait: screen.blit(portrait,portrait.get_rect(center=pr.center))
        pygame.draw.rect(screen,border,pr,1,border_radius=5)
        self.text(screen,f"{f['name']} | LV {f['level']}",self.name_font,(x+213,80),max_width=230)
        self.bar(screen,(x+99,94,230,18),f['hp'],f['max_hp'],(40,145,105) if player else (166,45,65),f"HP {f['hp']}/{f['max_hp']}")
        self.bar(screen,(x+99,115,230,16),f['mana'],f['max_mana'],(45,95,170),f"MP {f['mana']}/{f['max_mana']}")
        if player:
            pulse=1+0.09*math.sin(pygame.time.get_ticks()/220)
            for i in range(3):
                hx=x+110+i*23; hy=145; r=round(5*pulse) if i<lives else 5
                c=(230,75,90) if i<lives else (65,60,70)
                pygame.draw.circle(screen,c,(hx-r,hy),r); pygame.draw.circle(screen,c,(hx+r,hy),r)
                pygame.draw.polygon(screen,c,[(hx-2*r,hy+1),(hx+2*r,hy+1),(hx,hy+12)])
            self.text(screen,f"{lives}/3 | XP {f['xp']}/{xp_max}",self.small_font,(x+257,150),max_width=140)
        else:
            self.text(screen,'RAGE MODE' if f.get('rage') else f['class_type'].upper(),self.small_font,(x+214,150),border)

    def controls(self, screen, buttons, message, ready):
        self.panel(screen,(15,585,screen.get_width()-30,120))
        self.text(screen,message,self.name_font,(screen.get_width()//2,609),max_width=screen.get_width()-80)
        for i,b in enumerate(buttons):
            r=b.rect; hover=ready and r.collidepoint(pygame.mouse.get_pos())
            self.panel(screen,r,(255,218,140) if hover else GOLD if ready else (95,88,78))
            cx,cy=r.x+32,r.centery; c=IVORY if ready else (145,140,135)
            if i==0:
                pygame.draw.line(screen,c,(cx-9,cy+10),(cx+10,cy-10),4); pygame.draw.line(screen,GOLD,(cx-12,cy),(cx,cy+12),3)
            elif i==1:
                pygame.draw.polygon(screen,c,[(cx,cy-12),(cx+4,cy-4),(cx+12,cy),(cx+4,cy+4),(cx,cy+12),(cx-4,cy+4),(cx-12,cy),(cx-4,cy-4)])
            elif i==2:
                pygame.draw.polygon(screen,c,[(cx-10,cy-10),(cx+10,cy-10),(cx+8,cy+4),(cx,cy+12),(cx-8,cy+4)],2)
            else:
                pygame.draw.rect(screen,c,(cx-8,cy-5,16,16),2,border_radius=4); pygame.draw.rect(screen,c,(cx-4,cy-11,8,6),2)
            self.text(screen,b.text,self.button_font,(r.centerx+12,cy),c)