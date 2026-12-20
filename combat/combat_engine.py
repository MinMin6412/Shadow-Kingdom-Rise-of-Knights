import random


class CombatEngine:

    def __init__(self, player_team, enemy_team):

        self.player_team = player_team
        self.enemy_team = enemy_team

        self.round_number = 1

        self.battle_log = []

        self.critical_chance = 0.15
        self.critical_multiplier = 1.5

        self.battle_finished = False
        self.winner = None

    def calculate_damage(self, attacker, defender):

        attack = attacker["attack"]
        defense = defender["defense"]

        random_bonus = random.randint(-5, 10)

        damage = attack - defense + random_bonus

        damage = max(1, damage)

        is_critical = (
            random.random() < self.critical_chance
        )

        if is_critical:

            damage = int(
                damage * self.critical_multiplier
            )

        if defender.get("defending", False):

            damage = max(1, int(damage * 0.5))

        return damage, is_critical

    def attack(self, attacker, defender):

        if self.battle_finished:
            return None

        if not attacker["alive"]:
            return None

        if not defender["alive"]:
            return None

        if attacker["side"] == defender["side"]:
            return None

        attacker["defending"] = False

        damage, is_critical = self.calculate_damage(
            attacker, defender
        )

        old_hp = defender["hp"]

        defender["hp"] = max(
            0, defender["hp"] - damage
        )

        actual_damage = old_hp - defender["hp"]

        message = (
            f"{attacker['name']} attacks "
            f"{defender['name']} "
            f"for {actual_damage} damage!"
        )

        if is_critical:
            message = "CRITICAL HIT! " + message

        self.add_log(message)

        if defender["hp"] == 0:

            defender["alive"] = False

            self.add_log(
                f"{defender['name']} has been defeated!"
            )

        self.check_battle_result()

        return {
            "attacker": attacker["name"],
            "defender": defender["name"],
            "damage": actual_damage,
            "critical": is_critical,
            "remaining_hp": defender["hp"],
            "defeated": not defender["alive"]
        }
    def defend(self, fighter):

        if self.battle_finished:
            return False

        if not fighter["alive"]:
            return False

        fighter["defending"] = True

        self.add_log(
            f"{fighter['name']} takes a defensive stance."
        )

        return True

    def add_log(self, message):

        self.battle_log.append(message)

        print(message)

        if len(self.battle_log) > 100:

            self.battle_log.pop(0)


    def get_latest_logs(self, count=5):

        return self.battle_log[-count:]

    def get_alive_players(self):

        return [
            fighter
            for fighter in self.player_team
            if fighter["alive"]
        ]


    def get_alive_enemies(self):

        return [
            fighter
            for fighter in self.enemy_team
            if fighter["alive"]
        ]

    def check_battle_result(self):

        if self.battle_finished:
            return self.winner

        alive_players = self.get_alive_players()
        alive_enemies = self.get_alive_enemies()

        if not alive_players and not alive_enemies:

            self.battle_finished = True
            self.winner = "draw"

            self.add_log("DRAW!")

        elif not alive_enemies:

            self.battle_finished = True
            self.winner = "player"

            self.add_log(
                "VICTORY! Your team wins!"
            )

        elif not alive_players:

            self.battle_finished = True
            self.winner = "enemy"

            self.add_log(
                "DEFEAT! The enemy team wins!"
            )

        return self.winner