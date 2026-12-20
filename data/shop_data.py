ITEMS = {
    'steel_sword': ('Steel Sword', 500, 'weapon', 'ATK +15'),
    'knight_armor': ('Knight Armor', 750, 'armor', 'DEF +20'),
    'magic_ring': ('Magic Ring', 600, 'accessory', 'Mana +50'),
}

ITEMS['shadow_king_blade'] = ("Shadow King's Blade", None, 'weapon', 'ATK +40 | SPD +10')
BONUSES = {'steel_sword': {'attack': 15}, 'knight_armor': {'defense': 20}, 'magic_ring': {'mana': 50}, 'shadow_king_blade': {'attack': 40, 'speed': 10}}
RARITIES = {'steel_sword': 'Uncommon', 'knight_armor': 'Rare', 'magic_ring': 'Epic', 'shadow_king_blade': 'Legendary'}
RARITY_COLORS = {'Uncommon': (100,200,140), 'Rare': (110,165,245), 'Epic': (190,130,240), 'Legendary': (240,190,80)}