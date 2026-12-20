import math
import random
import pygame


class BattlefieldEnvironment:
    """Cached soft lighting and bounded, chapter-specific ambient particles."""
    COLORS = {1:(255,130,48),2:(110,180,210),3:(220,240,255),4:(255,75,25),5:(160,75,245)}

    def __init__(self, chapter, width, height):
        self.chapter = chapter if chapter in self.COLORS else 1
        self.width, self.height = width, height
        self.color = self.COLORS[self.chapter]
        self.rng = random.Random()
        self.time = 0.0
        self.layer = pygame.Surface((width,height), pygame.SRCALPHA)
        self.glow = self.soft_sprite(240, 240, self.color, 65)
        self.fog = self.soft_sprite(420, 100, (155,170,185) if chapter != 5 else self.color, 35)
        self.particles = [self.spawn(True) for _ in range(95 if chapter == 3 else 55)]

    @staticmethod
    def soft_sprite(w, h, color, opacity):
        surface = pygame.Surface((w,h), pygame.SRCALPHA)
        for i in range(24,0,-1):
            f = i/24
            rw,rh = max(1,round(w*f)),max(1,round(h*f))
            pygame.draw.ellipse(surface, (*color, round(opacity*(1-f)**1.6)), ((w-rw)//2,(h-rh)//2,rw,rh))
        return surface

    def spawn(self, initial=False):
        snow = self.chapter == 3
        return [self.rng.uniform(0,self.width), self.rng.uniform(85,590) if initial else (85 if snow else 590), self.rng.uniform(35,100) if snow else self.rng.uniform(-18,18), self.rng.uniform(45,115)*(1 if snow else -1), self.rng.randint(1,3), self.rng.uniform(0,math.tau)]

    def update(self, dt):
        dt = max(0,min(float(dt),.1))
        self.time += dt
        for i,p in enumerate(self.particles):
            p[0] = (p[0]+(p[2]+12*math.sin(self.time+p[5]))*dt)%self.width
            p[1] += p[3]*dt
            if not 85 <= p[1] <= 590:
                self.particles[i] = self.spawn()

    def draw(self, screen):
        t = self.time
        if self.chapter in (1,4,5):
            for i, fraction in enumerate((.12,.50,.88)):
                self.glow.set_alpha(round(155+65*math.sin(t*2.1+i*2)))
                screen.blit(self.glow,(round(self.width*fraction-120),round(self.height*.64-120)))
        if self.chapter in (1,2,3,4,5):
            for i in range(4):
                x = round((i*370+t*(32 if self.chapter==3 else 15))%(self.width+420)-420)
                self.fog.set_alpha(180 if self.chapter in (2,3) else 95)
                screen.blit(self.fog,(x,round(self.height*.60+i%3*25)))
        self.layer.fill((0,0,0,0))
        for x,y,vx,vy,r,phase in self.particles:
            a = round(125+65*math.sin(t*2+phase))
            pos = (round(x),round(y))
            if self.chapter==3:
                pygame.draw.line(self.layer,(*self.color,a),pos,(round(x-vx*.055),round(y-vy*.055)),r)
            else:
                pygame.draw.circle(self.layer,(*self.color,25),pos,r+3)
                pygame.draw.circle(self.layer,(*self.color,a),pos,r)
        screen.blit(self.layer,(0,0))