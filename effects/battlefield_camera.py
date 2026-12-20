import math

class BattlefieldCamera:
    def __init__(self, width, height):
        self.width, self.height = width, height
        self.zoom = 1.0
        self.x, self.y = width / 2, height / 2
        self._scaled = None

    def update(self, dt, animation, sequence=None, result=False):
        zoom, x, y = 1.0, self.width / 2, self.height / 2
        if not result and sequence is not None:
            zoom = 1.12 if sequence.boss else 1.09
            x = 340 if sequence.fighter['side'] == 'player' else 940
            y = 390
        elif not result and animation.active and animation.action != 'guard':
            t = animation.elapsed
            envelope = min(1., t / .25, max(0., (animation.DURATION-t)/.35))
            critical = getattr(animation, 'critical', False) and t >= animation.IMPACT
            zoom += (.12 if critical else .07) * envelope
            target = 940 if animation.attacker['side'] == 'player' else 340
            x += (target-x) * envelope * .65
            y = 390
        blend = 1-math.exp(-8*max(0,dt))
        self.zoom += (zoom-self.zoom)*blend
        self.x += (x-self.x)*blend
        self.y += (y-self.y)*blend
        if abs(self.zoom-1)<.0005 and zoom==1: self.zoom=1.

    def geometry(self, shake=(0,0)):
        w,h=self.width,self.height
        sw,sh=round(w*self.zoom),round(h*self.zoom)
        sx,sy=sw/w,sh/h
        dx=round(w/2-self.x*sx+shake[0])
        dy=round(h/2-self.y*sy+shake[1])
        return sw,sh,max(w-sw,min(0,dx)),max(h-sh,min(0,dy))

    def render(self, scene, screen, hitboxes, shake=(0,0)):
        import pygame
        sw,sh,dx,dy=self.geometry(shake)
        if (sw,sh)==scene.get_size():
            screen.blit(scene,(0,0))
        else:
            if self._scaled is None or self._scaled.get_size() != (sw,sh):
                self._scaled = pygame.Surface((sw,sh), depth=scene.get_bitsize(), masks=scene.get_masks())
            pygame.transform.smoothscale(scene,(sw,sh),self._scaled)
            screen.blit(self._scaled,(dx,dy))
        sx,sy=sw/self.width,sh/self.height
        hitboxes[:] = [(pygame.Rect(round(r.x*sx+dx),round(r.y*sy+dy),round(r.w*sx),round(r.h*sy)),f) for r,f in hitboxes]