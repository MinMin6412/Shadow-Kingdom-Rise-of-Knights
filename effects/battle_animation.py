import math

class BattleAnimation:
    # approach, impact, return start, total, reach (seconds/pixels)
    PROFILES = {'warrior': (.45,.70,.95,1.45,110),
                'tanker': (.65,.95,1.25,1.95,95),
                'assassin': (.30,.48,.65,1.05,85),
                'mage': (0,.85,1.05,1.40,0),
                'boss': (.55,.90,1.20,1.80,145)}
    DURATION=1.45
    IMPACT=.70
    def __init__(self):
        self.elapsed=0.; self.active=False; self.attacker=None
        self.hits=[]; self.action=None; self.travel=0
        self.approach=.45; self.retreat=.95; self.ranged=False
        self.launch=.20
    def start(self, attacker, hits, action, distance=600, reach=110):
        self.attacker,self.hits,self.action=attacker,hits,action
        self.elapsed,self.active=0.,True
        kind=attacker.get('class_type','warrior')
        self.approach,self.IMPACT,self.retreat,self.DURATION,preferred=self.PROFILES.get(kind,self.PROFILES['warrior'])
        self.ranged=kind=='mage' or (kind=='boss' and action=='skill')
        if self.ranged:
            self.approach=0; self.launch=self.IMPACT*.35
        self.travel=0 if action=='guard' or self.ranged else max(0,distance-(preferred or reach))
        if action=='guard':
            self.IMPACT=.35; self.DURATION=.8; self.retreat=.8
    def update(self,dt):
        if not self.active: return False
        self.elapsed+=max(0,dt)
        if self.elapsed>=self.DURATION:
            self.active=False; return True
        return False
    def pose(self):
        if self.action=='guard': return 'defend'
        if self.travel and (self.elapsed<self.approach or self.elapsed>=self.retreat): return 'run'
        return 'attack'
    def pose_progress(self):
        t=self.elapsed
        if self.pose()=='run':
            if t<self.approach: return t/self.approach,False
            return (t-self.retreat)/(self.DURATION-self.retreat),True
        if self.pose()=='attack':
            start=self.approach if self.travel else 0
            # Middle frame coincides with impact.
            if t<self.IMPACT: return .5*(t-start)/max(.001,self.IMPACT-start),False
            return .5+.5*(t-self.IMPACT)/max(.001,self.retreat-self.IMPACT),False
        return t/self.DURATION,False
    def offset(self,fighter):
        if not self.active: return 0
        t=self.elapsed
        if fighter is self.attacker:
            if not self.travel: return 0
            p=t/self.approach if t<self.approach else max(0,1-(t-self.retreat)/(self.DURATION-self.retreat)) if t>=self.retreat else 1
            return round(self.travel*p*(1 if fighter['side']=='player' else -1))
        if self.damage(fighter) is not None:
            return round(9*math.sin((t-self.IMPACT)*65)*max(0,1-(t-self.IMPACT)/.3))
        return 0
    def damage(self,fighter):
        if self.active and self.elapsed>=self.IMPACT:
            return next((amount for target,amount in self.hits if target is fighter),None)
        return None