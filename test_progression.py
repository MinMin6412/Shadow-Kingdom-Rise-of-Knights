from combat.progression import Progression

members = [{'name': 'Kim', 'level': 1}, {'name': 'Luna', 'level': 1}]
game = {}
result = {'title': 'VICTORY', 'gold': 250, 'xp': 120}
assert len(Progression.collect(game, members, result)) == 2
assert all(m['level'] == 2 and m['xp'] == 20 for m in members)
Progression.collect(game, members, result)
assert game['gold'] == 250 and members[0]['xp'] == 20
Progression.collect(game, members, {'title': 'VICTORY', 'gold': 250, 'xp': 120})
assert members[0]['xp'] == 140 and game['gold'] == 500
Progression.collect(game, members, {'title': 'DEFEAT', 'gold': 0, 'xp': 0})
assert members[0]['xp'] == 140
assert Progression.add_xp(members[0], 210) == 2
assert members[0]['level'] == 4 and members[0]['xp'] == 0
assert Progression.scaled_stats(dict(hp=150,mana=60,attack=35,defense=20,speed=20),2) == dict(hp=165,mana=70,attack=40,defense=23,speed=22)
print('ALL PROGRESSION TESTS PASSED!')