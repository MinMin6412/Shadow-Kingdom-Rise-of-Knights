from combat.shop import Shop

data = {'gold': 1500}
shop = Shop(data)
assert shop.buy('steel_sword')[0]
assert data['gold'] == 1000
assert shop.buy('steel_sword')[0]
assert data['equipment_inventory']['steel_sword'] == 2
assert not shop.buy('knight_armor')[0]
assert not shop.buy('invalid')[0]
assert data['gold'] == 500
assert Shop(data).buy('steel_sword')[0]
assert data['gold'] == 0
assert not Shop({}).buy('magic_ring')[0]
print('ALL SHOP TESTS PASSED!')