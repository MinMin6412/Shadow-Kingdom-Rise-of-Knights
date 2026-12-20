import math

class DeathSequence:
    def __init__(self, fighter, revive=False):
        self.fighter = fighter
        self.revive = revive
        self.boss = fighter['class_type'] == 'boss'
        self.duration = 2.4 if revive or self.boss else 1.1
        self.elapsed = 0.0

    def update(self, dt):
        self.elapsed = min(self.duration, self.elapsed + max(0, dt))
        return self.elapsed >= self.duration

    @property
    def collapse(self):
        return min(1.0, self.elapsed / .65)

    def draw(self, screen, x, y):
        import pygame
        t = self.elapsed
        layer = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        color = (255, 211, 105) if self.revive else (173, 93, 255) if self.boss else (125, 180, 240)
        p = t / self.duration
        for i in range(32):
            a = i * 2.399 + t * 1.8
            r = 25 + 65 * p + (i % 5) * 7
            px = int(x + math.cos(a) * r)
            py = int(y - 15 - p * (100 + i % 9 * 18) + math.sin(a) * 15)
            pygame.draw.circle(layer, (*color, int(210 * math.sin(math.pi * min(.99, p + .05)))), (px, py), 2 + i % 3)
        if self.revive and t > .65:
            alpha = int(125 * math.sin(math.pi * (t-.65)/(self.duration-.65)))
            pygame.draw.ellipse(layer, (*color, max(0, alpha)), (x-100,y-25,200,45), 4)
            pygame.draw.polygon(layer, (*color, max(0, alpha//3)), [(x-85,y),(x-35,y-340),(x+35,y-340),(x+85,y)])
        screen.blit(layer,(0,0))