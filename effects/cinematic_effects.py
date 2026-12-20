import math
import random
import pygame


class CinematicEffects:
    """Visual-only particles and impact effects; no combat state changes."""
    COLORS = {1: (255, 145, 55), 2: (125, 190, 240),
              3: (230, 245, 255), 4: (255, 85, 35), 5: (175, 95, 255)}

    def __init__(self, chapter, width, height):
        self.chapter = chapter
        self.width, self.height = width, height
        self.color = self.COLORS.get(chapter, self.COLORS[1])
        self.rng = random.Random()
        self.layer = pygame.Surface((width, height), pygame.SRCALPHA)
        self.particles = [self.spawn(True) for _ in range(65)]
        self.time = 0.0

    def spawn(self, initial=False):
        snow = self.chapter == 3
        return [self.rng.uniform(0, self.width),
                self.rng.uniform(100, 580) if initial else (95 if snow else 575),
                self.rng.uniform(-20, 20),
                self.rng.uniform(30, 85) * (1 if snow else -1),
                self.rng.randint(1, 3), self.rng.uniform(0, math.tau)]

    def update(self, dt):
        dt = max(0, min(dt, 0.1))
        self.time += dt
        for i, p in enumerate(self.particles):
            p[0] += (p[2] + 12 * math.sin(self.time + p[5])) * dt
            p[1] += p[3] * dt
            p[0] %= self.width
            if p[1] < 95 or p[1] > 580:
                self.particles[i] = self.spawn()

    def draw_environment(self, screen):
        self.layer.fill((0, 0, 0, 0))
        if self.chapter in (2, 3, 5):
            for i in range(5):
                x = int((i * 310 + self.time * 12) % (self.width + 440) - 220)
                pygame.draw.ellipse(self.layer, (*self.color, 12), (x, 440 + i % 3 * 24, 440, 45))
        for x, y, vx, vy, r, phase in self.particles:
            alpha = int(100 + 65 * math.sin(self.time * 2 + phase))
            if self.chapter != 3:
                pygame.draw.circle(self.layer, (*self.color, 24), (int(x), int(y)), r + 3)
            pygame.draw.circle(self.layer, (*self.color, alpha), (int(x), int(y)), r)
        screen.blit(self.layer, (0, 0))

    def shake(self, animation):
        if not animation.active or not animation.hits:
            return (0, 0)
        t = animation.elapsed - animation.IMPACT
        if not 0 <= t < .22:
            return (0, 0)
        power = 8 if getattr(animation, 'critical', False) else 4
        return (round(power * (1-t/.22)*math.sin(t*95)),
                round(power * (1-t/.22)*math.cos(t*80)))

    def draw_impact(self, screen, animation):
        if not animation.active or animation.action == 'guard':
            return
        a = animation.attacker
        kind = a.get('class_type', 'warrior')
        style = 'enemy' if a['side'] == 'enemy' and kind != 'boss' and not animation.ranged else kind
        color = {'warrior': (255,205,105), 'tanker': (100,230,210),
                 'assassin': (175,95,255), 'mage': (80,190,255),
                 'enemy': (255,80,100), 'boss': (190,75,255)}.get(style, (255,205,105))
        t = animation.elapsed
        direction = 1 if a['side'] == 'player' else -1
        origin, target = (340,940) if direction == 1 else (940,340)
        self.layer.fill((0,0,0,0))
        if animation.ranged and animation.launch <= t < animation.IMPACT:
            p = (t-animation.launch)/max(.001,animation.IMPACT-animation.launch)
            x = origin+(target-origin)*p
            for i in range(12,0,-1):
                pygame.draw.circle(self.layer, (*color, 150-i*10), (round(x-direction*i*8),385), max(2,18-i))
            for r, alpha in [(30,30),(20,95),(11,220)]:
                pygame.draw.circle(self.layer, (*color,alpha),(round(x),385),r)
            pygame.draw.circle(self.layer,(255,255,255,255),(round(x),385),6)
        if kind == 'assassin' and animation.pose() == 'run':
            x = origin+animation.offset(a)
            for i in range(1,7):
                pygame.draw.ellipse(self.layer, (*color, 85-i*10), (round(x-direction*i*13)-22,340,44,135),2)
        age = t-animation.IMPACT
        if 0 <= age < .38:
            p = age/.38
            alpha = round(255*(1-p))
            critical = getattr(animation,'critical',False)
            for fighter, amount in animation.hits:
                if amount <= 0: continue
                x = (340 if fighter['side']=='player' else 940)+animation.offset(fighter)
                y = 385
                if animation.ranged or kind == 'tanker':
                    for i in range(3):
                        r = round(12+110*p+i*12)
                        pygame.draw.circle(self.layer, (*color,alpha//(i+1)), (x,y),r,3)
                    if kind == 'tanker':
                        r = round(30+150*p)
                        pygame.draw.ellipse(self.layer,(*color,alpha),(x-r,550-r//4,2*r,max(1,r//2)),3)
                else:
                    for i in range(3):
                        rect = pygame.Rect(x-78-i*8,y-90-i*8,156+i*16,180+i*16)
                        start = -.9 if direction==1 else math.pi-.9
                        pygame.draw.arc(self.layer,(*color,alpha//(i+1)),rect,start,start+2.3, max(2,9-i*3))
                for i in range(24 if critical else 14):
                    angle = i*2.39996
                    d = (25+125*p)*(0.65+(i%5)*.12)
                    end = (round(x+math.cos(angle)*d),round(y+math.sin(angle)*d+35*p*p))
                    start = (round(end[0]-math.cos(angle)*15),round(end[1]-math.sin(angle)*15))
                    pygame.draw.line(self.layer,(*color,alpha),start,end,2)
                if age < .10:
                    pygame.draw.circle(self.layer,(255,245,220,round(160*(1-age/.10))),(x,y),round(18+age*150))
        screen.blit(self.layer,(0,0))