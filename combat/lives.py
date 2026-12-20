def resolve_death(data, combat):
    """Resolve a lethal hit once, after its damage animation."""
    if combat.winner != "enemy" or len(combat.player_team) != 1:
        return False
    hero = combat.player_team[0]
    if hero.get("death_resolved") or hero["alive"]:
        return False
    hero["death_resolved"] = True
    data["lives"] = max(0, data.get("lives", 3) - 1)
    if data["lives"]:
        hero.update(hp=hero["max_hp"], mana=hero["max_mana"], alive=True,
                    defending=False, death_resolved=False)
        combat.battle_finished = False
        combat.winner = None
        combat.add_log(f"Revived! {data['lives']} lives remaining.")
    return True