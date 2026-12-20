from combat.chapter_balance import chapter_balance, prepare_enemies
from combat.battle_result import BattleStats

class Manager:
    def generate_enemy_team(self):
        self.enemy_team = [{'level': 1} for _ in range(3)]
        return self.enemy_team

for chapter, level, gold, xp in [(1,1,250,120),(2,3,400,180),(3,5,600,260),(4,8,850,350),(5,12,1200,500)]:
    config = chapter_balance(chapter)
    assert config.level == level
    manager = Manager()
    assert all(e['level'] == level for e in prepare_enemies(manager, chapter))
    stats = BattleStats()
    for winner in ('player','enemy','draw'):
        result = stats.finish(winner, [], 1, 10, chapter)
        assert (result['gold'], result['xp']) == ((gold,xp) if winner == 'player' else (0,0))
assert BattleStats().finish('player', [], 1, 0)['gold'] == 250
print('ALL CHAPTER BALANCE TESTS PASSED!')