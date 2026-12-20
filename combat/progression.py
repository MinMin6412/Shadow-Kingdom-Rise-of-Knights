class Progression:
    GROWTH = {'hp': 15, 'mana': 10, 'attack': 5, 'defense': 3, 'speed': 2}

    @staticmethod
    def required_xp(level):
        return 100 + (level - 1) * 50

    @classmethod
    def add_xp(cls, member, amount):
        member.setdefault('level', 1)
        member.setdefault('xp', 0)
        member['xp'] += max(0, amount)
        old = member['level']
        while member['xp'] >= cls.required_xp(member['level']):
            member['xp'] -= cls.required_xp(member['level'])
            member['level'] += 1
        return member['level'] - old

    @classmethod
    def scaled_stats(cls, data, level):
        return {key: data[key] + bonus * (level - 1)
                for key, bonus in cls.GROWTH.items()}

    @classmethod
    def collect(cls, game_data, members, result):
        if result.get('collected'):
            return result['level_ups']
        changes = []
        if result['title'] == 'VICTORY':
            game_data['gold'] = game_data.get('gold', 0) + result['gold']
            for member in members:
                old = member.get('level', 1)
                if cls.add_xp(member, result['xp']):
                    changes.append((member['name'], old, member['level']))
            if members:
                game_data['level'] = members[0]['level']
        result['level_ups'] = changes
        result['collected'] = True
        return changes