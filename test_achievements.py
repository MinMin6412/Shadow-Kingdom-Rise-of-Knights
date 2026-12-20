from combat.achievements import Achievements

def result(title='VICTORY'):
    return dict(title=title, gold=1200, xp=500)

data = {}
assert not Achievements.apply(data, 4, result())
assert not Achievements.apply(data, 5, result('DEFEAT'))
r = result()
assert Achievements.apply(data, 5, r)
assert (r['gold'], r['xp']) == (2200, 800)
assert data['ending_pending'] and len(data['achievements']) == 2
assert not Achievements.apply(data, 5, r)
replay = result()
assert not Achievements.apply(data, 5, replay)
assert (replay['gold'], replay['xp']) == (1200, 500)
print('ALL ACHIEVEMENT TESTS PASSED!')