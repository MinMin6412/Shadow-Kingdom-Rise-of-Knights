from combat.boss_ai import BossAI
from combat.boss import create_shadow_king
from combat.combat_engine import CombatEngine

def player(name):
    return dict(name=name, hp=500, max_hp=500, defense=20, attack=40, side='player', alive=True, defending=False)

boss = create_shadow_king()
a, b = player('A'), player('B')
c = CombatEngine([a,b],[boss]); ai = BossAI()
assert ai.act(c,boss)[0]=='skill' and a['hp']==387 and boss['mana']==270
ai.act(c,boss)
old = b['hp']; assert ai.act(c,boss)[0]=='skill' and b['hp']==old-51
assert ai.act(c,boss)[0]=='guard' and boss['defending']
boss['hp']=450
assert ai.update_rage(boss,c) and boss['attack']==123 and boss['speed']==35
assert not ai.update_rage(boss,c) and boss['attack']==123
boss['mana']=0
assert ai.act(c,boss)[0]=='attack' and not boss['defending']
a['hp']=1; b['hp']=1; boss['mana']=60; ai.turns=5
assert ai.act(c,boss)[0]=='skill' and c.winner=='enemy'
assert ai.act(c,boss) is None
print('ALL BOSS AI TESTS PASSED!')