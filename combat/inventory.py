class Inventory:
    ITEMS = {
        'health': ('Health Potion', 50, 0),
        'mana': ('Mana Potion', 0, 40),
        'elixir': ('Elixir', 30, 30),
    }

    def __init__(self):
        self.quantities = {'health': 3, 'mana': 3, 'elixir': 1}

    def use(self, key, fighter):
        if key not in self.ITEMS:
            return False, 'Unknown item.'
        if not fighter['alive']:
            return False, 'Cannot heal a defeated fighter.'
        if self.quantities[key] <= 0:
            return False, 'No items remaining!'
        name, hp, mp = self.ITEMS[key]
        hp = max(0, min(hp, fighter['max_hp'] - fighter['hp']))
        mp = max(0, min(mp, fighter['max_mana'] - fighter['mana']))
        if not (hp or mp):
            return False, 'Already full!'
        fighter['hp'] += hp
        fighter['mana'] += mp
        self.quantities[key] -= 1
        fighter['defending'] = False
        return True, f"{fighter['name']} uses {name}: +{hp} HP, +{mp} MP"