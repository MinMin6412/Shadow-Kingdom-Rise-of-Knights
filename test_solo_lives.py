from combat.combat_engine import CombatEngine
from combat.lives import resolve_death
from core.team_manager import TeamManager
from core.save_manager import SaveManager
from tempfile import TemporaryDirectory
from types import SimpleNamespace
m = TeamManager(); m.set_main_hero('Hero','warrior')
assert m.is_team_ready() and len(m.generate_enemy_team()) == 1
hero = dict(name='Hero',side='player',hp=100,max_hp=100,mana=0,max_mana=50,alive=True)
enemy = dict(name='Enemy',side='enemy',hp=80,alive=True)
data = {'lives':3}
c = CombatEngine([hero],[enemy])
for remaining in (2,1,0):
    hero.update(hp=0,alive=False)
    c.check_battle_result()
    assert resolve_death(data,c) and data['lives']==remaining
    assert not resolve_death(data,c)
    assert enemy['hp']==80
    assert hero['alive']==bool(remaining)
    if remaining: assert hero['hp']==100 and hero['mana']==50 and not c.battle_finished
assert c.battle_finished and c.winner=='enemy'
with TemporaryDirectory() as d:
    g=SimpleNamespace(game_data=data,team_manager=m)
    s=SaveManager(d); s.save(g); g.game_data={'lives':3}; s.load(g)
    assert g.game_data['lives']==0
    g.game_data={}; m.player_team += [m.create_member('A','mage'),m.create_member('B','tanker')]
    s.save(g); s.load(g); assert len(m.player_team)==1 and g.game_data['lives']==3
print('SOLO LIVES TESTS PASSED')
