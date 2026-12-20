import random


class EnemyAI:

    @staticmethod
    def choose_target(attacker, player_team):

        targets = [
            f for f in player_team
            if f["alive"]
        ]

        if not targets:
            return None

        class_type = attacker["class_type"]

        if class_type == "warrior":

            return min(
                targets,
                key=lambda f: (
                    f["hp"] / max(1, f["max_hp"])
                )
            )

        if class_type == "tanker":

            return max(
                targets,
                key=lambda f: f["attack"]
            )

        if class_type == "assassin":

            return min(
                targets,
                key=lambda f: f["defense"]
            )

        if class_type == "mage":

            return min(
                targets,
                key=lambda f: f["hp"]
            )

        return random.choice(targets)