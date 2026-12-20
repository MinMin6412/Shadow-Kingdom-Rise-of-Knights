from combat.boss import create_shadow_king
from combat.chapter_balance import chapter_balance

boss = create_shadow_king()
assert boss['hp'] == boss['max_hp'] == 1500
assert boss['mana'] == boss['max_mana'] == 300
assert boss['level'] == chapter_balance(5).level == 15
assert boss['side'] == 'enemy' and boss['alive']
assert boss['attack'] == 95 and boss['defense'] == 45 and boss['speed'] == 25
boss['hp'] = 0
assert create_shadow_king()['hp'] == 1500
assert [chapter_balance(i).level for i in range(1,5)] == [1,3,5,8]
assert chapter_balance(5).gold == 1200 and chapter_balance(5).xp == 500
print('ALL BOSS DATA TESTS PASSED!')