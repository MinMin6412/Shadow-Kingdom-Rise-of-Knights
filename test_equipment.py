from combat.equipment import Equipment

a,b={'name':'A'},{'name':'B'}
data={'equipment_inventory':{'steel_sword':1,'knight_armor':2,'magic_ring':1}}
team=[a,b]
e=Equipment(data,team)
assert e.equip(a,'steel_sword')[0]
assert e.available('steel_sword')==0
assert not e.equip(b,'steel_sword')[0]
assert not e.equip(a,'steel_sword')[0]
assert e.unequip(a,'weapon')[0]
assert e.equip(b,'steel_sword')[0]
assert e.equip(a,'knight_armor')[0] and e.equip(b,'knight_armor')[0]
assert e.equip(a,'magic_ring')[0]
assert not e.equip({},'magic_ring')[0]
assert not e.unequip(a,'weapon')[0]
assert not e.equip(a,'unknown')[0]
assert Equipment(data,team).available('knight_armor')==0
team.remove(b)
assert e.available('steel_sword')==1
assert data['equipment_inventory']['steel_sword']==1
print('ALL EQUIPMENT TESTS PASSED!')