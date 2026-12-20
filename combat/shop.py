from data.shop_data import ITEMS

class Shop:
    def __init__(self, data):
        self.data = data

    def buy(self, key):
        if key not in ITEMS:
            return False, 'Unknown item.'
        name, price, _, _ = ITEMS[key]
        if price is None:
            return False, 'Boss reward only.'
        gold = self.data.get('gold', 0)
        if gold < price:
            return False, 'Not enough gold.'
        bag = self.data.setdefault('equipment_inventory', {})
        bag[key] = bag.get(key, 0) + 1
        self.data['gold'] = gold - price
        return True, f'Purchased {name}!'