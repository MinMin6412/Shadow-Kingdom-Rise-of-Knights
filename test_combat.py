from combat.combat_engine import CombatEngine


player = {
    "name": "Arthur",
    "class_type": "warrior",
    "side": "player",
    "hp": 150,
    "max_hp": 150,
    "attack": 35,
    "defense": 20,
    "alive": True
}


enemy = {
    "name": "Shadow",
    "class_type": "assassin",
    "side": "enemy",
    "hp": 100,
    "max_hp": 100,
    "attack": 45,
    "defense": 10,
    "alive": True
}


engine = CombatEngine(
    [player],
    [enemy]
)


print("\n=== NORMAL ATTACK TEST ===")

engine.critical_chance = 0

result = engine.attack(player, enemy)

print(result)
print("Enemy HP:", enemy["hp"])

assert enemy["hp"] < 100


print("\n=== DEFENSE TEST ===")

engine.defend(player)

assert player["defending"] is True

result = engine.attack(enemy, player)

print(result)
print("Player HP:", player["hp"])


print("\n=== CRITICAL HIT TEST ===")

engine.critical_chance = 1.0

result = engine.attack(player, enemy)

assert result["critical"] is True

print(result)


print("\n=== DEATH TEST ===")

enemy["hp"] = 1

engine.attack(player, enemy)

assert enemy["hp"] == 0
assert enemy["alive"] is False


print("\n=== VICTORY TEST ===")

assert engine.battle_finished is True
assert engine.winner == "player"


print("\n=== BATTLE LOG ===")

for log in engine.get_latest_logs(10):

    print(log)


print("\nALL COMBAT TESTS PASSED!")