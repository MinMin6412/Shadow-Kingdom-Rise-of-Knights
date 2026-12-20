import math
import random
import pygame


class StoryEffects:
    COLORS = {1:(255,157,66), 2:(100,230,170), 3:(225,240,255),
              4:(255,85,45), 5:(177,100,255)}

    def __init__(self, chapter, width, height):
        self.chapter, self.w, self.h = chapter, width, height
        self.color = self.COLORS.get(chapter, self.COLORS[1])
        self.layer = pygame.Surface((width, height), pygame.SRCALPHA)
        self.age = 0.0
        self.rng = random.Random()
        self.particles = [self.spawn() for _ in range(48 if chapter == 3 else 32)]
        self.mist = pygame.Surface((360, 90), pygame.SRCALPHA)
        for i in range(12, 0, -1):
            pygame.draw.ellipse(self.mist, (*self.color, 3+i),
                                (180-i*15,45-i*3, i*30,i*6))

    def spawn(self):
        r = self.rng
        return [r.uniform(0,self.w), r.uniform(100,610), r.uniform(12,48),
                r.uniform(1,3), r.uniform(0,math.tau)]

    def update(self, dt):
        dt = max(0,min(dt,0.1))
        self.age += dt
        for p in self.particles:
            p[0] += (28 if self.chapter == 3 else 9)*dt + math.sin(self.age+p[4])*12*dt
            p[1] += p[2]*dt*(1 if self.chapter == 3 else -1)
            p[0] %= self.w
            if p[1] < 100 or p[1] > 610:
                p[:] = self.spawn()
                p[1] = 100 if self.chapter == 3 else 610

    def draw(self, screen):
        self.layer.fill((0,0,0,0))
        for x,y,speed,radius,phase in self.particles:
            a = int(100+65*math.sin(self.age*2+phase))
            pos = (int(x),int(y))
            if self.chapter != 3:
                pygame.draw.circle(self.layer, (*self.color, a//5), pos, int(radius*3))
            pygame.draw.circle(self.layer, (*self.color,a), pos, max(1,int(radius)))
        if self.chapter in (1,2,4,5):
            for i in range(4):
                x = int((self.age*12+i*390)%(self.w+360))-360
                self.layer.blit(self.mist,(x,310+i*19))
        screen.blit(self.layer,(0,0))