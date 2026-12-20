from combat.equipment import Equipment
from combat.shop import Shop
from combat.achievements import Achievements
from combat.progression import Progression
from data.character_data import CHARACTER_CLASSES
hero={'name':'A','level':5,'class_type':'warrior'}
data={'gold':2000}
e=Equipment(data,[hero]); shop=Shop(data)
base=Progression.scaled_stats(CHARACTER_CLASSES['warrior'],5)
for key in ('steel_sword','knight_armor','magic_ring'):
    assert shop.buy(key)[0] and e.equip(hero,key)[0]
assert Equipment.apply_stats(hero,base)==dict(hp=210,attack=70,defense=52,speed=28,mana=150)
assert base['attack']==55
assert not shop.buy('shadow_king_blade')[0]
r=dict(title='VICTORY',gold=1200,xp=500)
assert Achievements.apply(data,5,r)
assert not Achievements.apply(data,5,dict(title='VICTORY',gold=1200,xp=500))
assert e.available('shadow_king_blade')==1
assert e.equip(hero,'shadow_king_blade')[0]
assert e.available('steel_sword')==1
assert Equipment.apply_stats(hero,base)['attack']==95
assert Equipment.apply_stats(hero,base)['speed']==38
assert e.unequip(hero,'weapon')[0]
assert Equipment.apply_stats(hero,base)['attack']==55
print('ALL EQUIPMENT STAT TESTS PASSED!')