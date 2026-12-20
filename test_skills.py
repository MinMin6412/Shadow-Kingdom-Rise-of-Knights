from combat.combat_engine import CombatEngine
from combat.skill_system import SkillSystem

def fighter(kind, side, mana=100):
    return dict(class_type=kind, side=side, name=kind, skill=kind, mana=mana, hp=100, alive=True, attack=50, defense=20, defending=False)

for kind, expected in [('warrior',70), ('assassin',65), ('mage',30), ('tanker',0)]:
    a = fighter(kind,'player')
    b,c = fighter('warrior','enemy'),fighter('mage','enemy')
    engine = CombatEngine([a],[b,c])
    ok,_ = SkillSystem.use(engine,a,b)
    assert ok and a['mana'] == 100-SkillSystem.COSTS[kind]
    assert b['hp'] == 100-expected
    assert c['hp'] == (70 if kind=='mage' else 100)
    assert a['defending'] == (kind=='tanker')
    a['mana']=0
    assert not SkillSystem.use(engine,a,b)[0]
    assert a['mana']==0 and b['hp']==100-expected
print('ALL SKILL TESTS PASSED!')