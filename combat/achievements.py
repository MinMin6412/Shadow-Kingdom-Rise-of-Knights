class Achievements:
    BONUS_GOLD = 1000
    BONUS_XP = 300

    @classmethod
    def apply(cls, data, chapter, result):
        if result.get('achievement_checked'):
            return False
        result['achievement_checked'] = True
        if chapter != 5 or result['title'] != 'VICTORY':
            return False
        unlocked = data.setdefault('achievements', [])
        if 'Kingdom Savior' in unlocked:
            return False
        unlocked.extend(['Kingdom Savior', 'Legendary Victory'])
        result['gold'] += cls.BONUS_GOLD
        result['xp'] += cls.BONUS_XP
        bag = data.setdefault('equipment_inventory', {})
        bag['shadow_king_blade'] = bag.get('shadow_king_blade', 0) + 1
        result['legendary_item'] = True
        result['legendary'] = True
        data['ending_pending'] = True
        return True