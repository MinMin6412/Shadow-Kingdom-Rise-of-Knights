from effects.battle_animation import BattleAnimation

a = BattleAnimation()
hero = {'side': 'player'}
enemy = {'side': 'enemy'}
a.start(hero, [(enemy, 25)], 'attack')
assert a.active
assert a.damage(enemy) is None
assert not a.update(0.25)
assert a.offset(hero) > 0
assert a.damage(enemy) == 25
assert a.update(0.5)
assert not a.active
assert a.offset(hero) == 0
assert not a.update(1)
print('ALL ANIMATION TESTS PASSED!')