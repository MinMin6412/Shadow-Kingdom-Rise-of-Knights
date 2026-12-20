class BossAI:
    COSTS = {'Shadow Slash': 30, 'Dark Explosion': 60, 'Shadow Shield': 25}

    def __init__(self):
        self.turns = 0

    def update_rage(self, boss, combat):
        if boss['alive'] and not boss.get('rage') and boss['hp'] * 10 <= boss['max_hp'] * 3:
            boss['rage'] = True
            boss['attack'] = int(boss['attack'] * 1.3)
            boss['speed'] += 10
            combat.add_log('The Shadow King enters RAGE MODE!')
            return True
        return False

    def act(self, combat, boss):
        targets = combat.get_alive_players()
        if combat.battle_finished or not boss['alive'] or not targets:
            return None
        self.update_rage(boss, combat)
        self.turns += 1
        target = min(targets, key=lambda f: f['hp'])
        if self.turns % 4 == 0 and not boss.get('defending'):
            skill = 'Shadow Shield'
        elif self.turns % 3 == 0 :
            skill = 'Dark Explosion'
        else:
            skill = 'Shadow Slash'
        cost = self.COSTS[skill]
        if boss['mana'] < cost:
            result = combat.attack(boss, target)
            return ('attack', f"Shadow King attacks {target['name']} for {result['damage']} damage!")
        boss['mana'] -= cost
        boss['defending'] = False
        if skill == 'Shadow Shield':
            combat.defend(boss)
            return ('guard', 'Shadow King casts Shadow Shield!')
        victims = targets if skill == 'Dark Explosion' else [target]
        multiplier = .75 if skill == 'Dark Explosion' else 1.4
        total = 0
        for victim in victims:
            damage = max(1, int(boss['attack'] * multiplier) - victim['defense'])
            if victim.get('defending'):
                damage = max(1, damage // 2)
            damage = min(damage, victim['hp'])
            victim['hp'] -= damage
            total += damage
            combat.add_log(f"{skill}: {victim['name']} takes {damage} damage!")
            if victim['hp'] == 0:
                victim['alive'] = False
                combat.add_log(f"{victim['name']} has been defeated!")
        combat.check_battle_result()
        return ('skill', f'{skill}! {total} total damage.')
class BossAI:
    COSTS = {'Shadow Slash': 30, 'Dark Explosion': 60, 'Shadow Shield': 25}

    def __init__(self):
        self.turns = 0

    def update_rage(self, boss, combat):
        if boss['alive'] and not boss.get('rage') and boss['hp'] * 10 <= boss['max_hp'] * 3:
            boss['rage'] = True
            boss['attack'] = int(boss['attack'] * 1.3)
            boss['speed'] += 10
            combat.add_log('The Shadow King enters RAGE MODE!')
            return True
        return False

    def act(self, combat, boss):
        targets = combat.get_alive_players()
        if combat.battle_finished or not boss['alive'] or not targets:
            return None
        self.update_rage(boss, combat)
        self.turns += 1
        target = min(targets, key=lambda f: f['hp'])
        if self.turns % 4 == 0 and not boss.get('defending'):
            skill = 'Shadow Shield'
        elif self.turns % 3 == 0 :
            skill = 'Dark Explosion'
        else:
            skill = 'Shadow Slash'
        cost = self.COSTS[skill]
        if boss['mana'] < cost:
            result = combat.attack(boss, target)
            return ('attack', f"Shadow King attacks {target['name']} for {result['damage']} damage!")
        boss['mana'] -= cost
        boss['defending'] = False
        if skill == 'Shadow Shield':
            combat.defend(boss)
            return ('guard', 'Shadow King casts Shadow Shield!')
        victims = targets if skill == 'Dark Explosion' else [target]
        multiplier = .75 if skill == 'Dark Explosion' else 1.4
        total = 0
        for victim in victims:
            damage = max(1, int(boss['attack'] * multiplier) - victim['defense'])
            if victim.get('defending'):
                damage = max(1, damage // 2)
            damage = min(damage, victim['hp'])
            victim['hp'] -= damage
            total += damage
            combat.add_log(f"{skill}: {victim['name']} takes {damage} damage!")
            if victim['hp'] == 0:
                victim['alive'] = False
                combat.add_log(f"{victim['name']} has been defeated!")
        combat.check_battle_result()
        return ('skill', f'{skill}! {total} total damage.')