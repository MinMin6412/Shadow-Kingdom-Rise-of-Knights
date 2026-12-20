class TurnManager:

    def __init__(self, player_team, enemy_team):

        self.player_team = player_team
        self.enemy_team = enemy_team

        self.round_number = 1
        self.turn_index = 0

        self.turn_order = []

        self.build_turn_order()

    def build_turn_order(self):

        fighters = (
            self.player_team + self.enemy_team
        )

        alive_fighters = [
            fighter
            for fighter in fighters
            if fighter["alive"]
        ]

        self.turn_order = sorted(
            alive_fighters,
            key=lambda fighter: fighter["speed"],
            reverse=True
        )

        self.turn_index = 0

    def get_current_fighter(self):

        if not self.turn_order:
            return None

        if self.turn_index >= len(self.turn_order):
            return None

        return self.turn_order[self.turn_index]

    def next_turn(self):

        players_alive = any(
            f["alive"] for f in self.player_team
        )

        enemies_alive = any(
            f["alive"] for f in self.enemy_team
        )

        if not players_alive or not enemies_alive:
            return None

        self.turn_index += 1

        while self.turn_index < len(self.turn_order):

            fighter = self.turn_order[self.turn_index]

            if fighter["alive"]:
                return fighter

            self.turn_index += 1

        self.round_number += 1

        self.build_turn_order()

        return self.get_current_fighter()

    def is_player_turn(self):

        fighter = self.get_current_fighter()

        return (
            fighter is not None
            and fighter["side"] == "player"
        )

    def is_enemy_turn(self):

        fighter = self.get_current_fighter()

        return (
            fighter is not None
            and fighter["side"] == "enemy"
        )

    def get_upcoming_turns(self):

        return [
            fighter
            for fighter in self.turn_order[
                self.turn_index:
            ]
            if fighter["alive"]
        ]