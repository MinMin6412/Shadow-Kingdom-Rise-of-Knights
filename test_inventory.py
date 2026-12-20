from combat.inventory import Inventory

i = Inventory()
f = dict(name='Kim', alive=True, hp=120, max_hp=150, mana=10, max_mana=60, defending=True)
assert i.use('health', f)[0] and f['hp'] == 150 and i.quantities['health'] == 2
assert not i.use('health', f)[0] and i.quantities['health'] == 2
assert i.use('mana', f)[0] and f['mana'] == 50
f['hp'] = 100
assert i.use('elixir', f)[0] and (f['hp'], f['mana']) == (130, 60)
assert not i.use('elixir', f)[0]
f['alive'] = False
assert not i.use('health', f)[0]
assert not i.use('invalid', f)[0]
print('ALL INVENTORY TESTS PASSED!')