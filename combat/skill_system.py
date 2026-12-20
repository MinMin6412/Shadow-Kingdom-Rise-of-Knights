class SkillSystem:

    COSTS = {
        "warrior": 20,
        "tanker": 25,
        "assassin": 25,
        "mage": 40
    }

    @classmethod
    def use(cls, combat, attacker, target):

        kind = attacker["class_type"]
        cost = cls.COSTS.get(kind)

        # Validate skill
        if (
            combat.battle_finished
            or not attacker["alive"]
            or cost is None
        ):
            return False, "Skill unavailable."

        # Check mana
        if attacker["mana"] < cost:
            return False, "Not enough mana!"

        # Find opposing team
        opponents = (
            combat.enemy_team
            if attacker["side"] == "player"
            else combat.player_team
        )

        living = [
            f for f in opponents
            if f["alive"]
        ]

        if not living or (
            kind not in ("mage", "tanker")
            and not any(f is target for f in living)
        ):
            return False, "Select a living enemy."

        # Consume mana
        attacker["mana"] -= cost
        attacker["defending"] = False

        name = attacker["name"]
        skill = attacker["skill"]

        # Tanker skill
        if kind == "tanker":

            attacker["defending"] = True

            message = (
                f"{name} uses {skill}! "
                "Damage reduced by 50%."
            )

        else:

            targets = (
                living if kind == "mage"
                else [target]
            )

            total = 0

            for defender in targets:

                multiplier = {
                    "warrior": 1.8,
                    "assassin": 1.5,
                    "mage": 1.0
                }[kind]

                defense = defender["defense"] * (
                    0.5 if kind == "assassin"
                    else 1
                )

                damage = max(
                    1,
                    int(
                        attacker["attack"]
                        * multiplier
                        - defense
                    )
                )

                if defender.get("defending", False):

                    damage = max(1, damage // 2)

                actual = min(
                    defender["hp"],
                    damage
                )

                defender["hp"] -= actual
                total += actual

                combat.add_log(
                    f"{skill} hits "
                    f"{defender['name']} "
                    f"for {actual} damage!"
                )

                if defender["hp"] == 0:

                    defender["alive"] = False

                    combat.add_log(
                        f"{defender['name']} "
                        "has been defeated!"
                    )

            message = (
                f"{name} uses {skill}! "
                f"{total} total damage."
            )

        combat.add_log(message)
        combat.check_battle_result()

        return True, message