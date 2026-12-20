from combat.turn_manager import TurnManager


def create_fighter(name, speed, side):

    return {
        "name": name,
        "speed": speed,
        "side": side,
        "alive": True
    }


player_team = [
    create_fighter("Kim", 20, "player"),
    create_fighter("Guardian", 10, "player"),
    create_fighter("Luna", 18, "player")
]


enemy_team = [
    create_fighter("Reaper", 40, "enemy"),
    create_fighter("Dark Knight", 20, "enemy"),
    create_fighter("Shadow", 18, "enemy")
]


manager = TurnManager(
    player_team,
    enemy_team
)


print("\n=== TURN ORDER TEST ===")

for index, fighter in enumerate(manager.turn_order):

    print(
        index + 1,
        fighter["name"],
        "SPD:",
        fighter["speed"]
    )


assert manager.get_current_fighter()["name"] == "Reaper"


print("\n=== ROUND TEST ===")

for _ in range(7):

    fighter = manager.get_current_fighter()

    print(
        "Round:",
        manager.round_number,
        "| Turn:",
        fighter["name"]
    )

    manager.next_turn()


assert manager.round_number == 2


print("\n=== DEFEATED FIGHTER TEST ===")

player_team[0]["alive"] = False

manager.build_turn_order()

assert player_team[0] not in manager.turn_order


print("\nALL TURN TESTS PASSED!")