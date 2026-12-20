from combat.target_manager import TargetManager
from combat.enemy_ai import EnemyAI

warrior = dict(name="Kim", class_type="warrior", hp=120, max_hp=150, attack=35, defense=20, alive=True)
tanker = dict(name="Guardian", class_type="tanker", hp=180, max_hp=220, attack=22, defense=35, alive=True)
mage = dict(name="Luna", class_type="mage", hp=40, max_hp=90, attack=50, defense=8, alive=True)
team = [warrior, tanker, mage]
manager = TargetManager(team)
assert manager.get_selected_target() is warrior
assert manager.select_target(mage)
assert manager.get_selected_target() is mage
for kind in ("warrior", "tanker", "assassin", "mage"):
    assert EnemyAI.choose_target({"class_type": kind}, team) is mage
    print(kind, "targets Luna")
mage["alive"] = False
mage["hp"] = 0
assert not manager.select_target(mage)
assert manager.get_selected_target() is warrior
assert EnemyAI.choose_target({"class_type": "assassin"}, team) is warrior
for f in team:
    f["alive"] = False
assert manager.get_selected_target() is None
assert EnemyAI.choose_target({"class_type": "mage"}, team) is None
print("ALL TARGETING TESTS PASSED!")