from data.shop_data import ITEMS, BONUSES

SLOTS = ('weapon', 'armor', 'accessory')

class Equipment:
    def __init__(self, data, team):
        self.data, self.team = data, team

    def available(self, key):
        owned = self.data.get('equipment_inventory', {}).get(key, 0)
        used = sum(list(m.get('equipment', {}).values()).count(key) for m in self.team)
        return max(0, owned - used)

    def equip(self, member, key):
        if not any(m is member for m in self.team) or key not in ITEMS:
            return False, 'Invalid hero or item.'
        name, _, slot, _ = ITEMS[key]
        slots = member.get('equipment', {})
        if slots.get(slot) == key:
            return False, 'Already equipped.'
        if self.available(key) < 1:
            return False, 'No available copy.'
        member.setdefault('equipment', {})[slot] = key
        return True, f'Equipped {name}.'

    def unequip(self, member, slot):
        if not any(m is member for m in self.team) or slot not in SLOTS:
            return False, 'Invalid hero or slot.'
        key = member.get('equipment', {}).pop(slot, None)
        if key is None:
            return False, 'Slot is empty.'
        return True, f'Removed {ITEMS[key][0]}.'

    @staticmethod
    def apply_stats(member, base):
        stats = dict(base)
        for slot, key in member.get('equipment', {}).items():
            if key in ITEMS and ITEMS[key][2] == slot:
                for stat, bonus in BONUSES[key].items():
                    stats[stat] += bonus
        return stats