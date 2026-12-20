
from entities.character import Character


warrior = Character("Arthur", "warrior")
tanker = Character("Leon", "tanker")
assassin = Character("Shadow", "assassin")
mage = Character("Merlin", "mage")


characters = [
    warrior,
    tanker,
    assassin,
    mage
]


print("=== SHADOW KINGDOM ===")
print("=== CHARACTER SYSTEM TEST ===")


for character in characters:

    print("\n-------------------------")
    print("Name:", character.name)
    print("Class:", character.class_name)
    print("Level:", character.level)
    print("HP:", character.hp)
    print("Attack:", character.attack)
    print("Defense:", character.defense)
    print("Speed:", character.speed)
    print("Mana:", character.mana)
    print("Skill:", character.skill)


print("\n=== DAMAGE TEST ===")

warrior.take_damage(35)

print("Arthur HP:", warrior.hp)


print("\n=== HEALING TEST ===")

warrior.heal(20)

print("Arthur HP:", warrior.hp)


print("\n=== DEATH TEST ===")

warrior.take_damage(500)

print("Arthur HP:", warrior.hp)
print("Alive:", warrior.is_alive)


print("\n=== RESET TEST ===")

warrior.reset()

print("Arthur HP:", warrior.hp)
print("Alive:", warrior.is_alive)


# Automated checks
assert warrior.hp == 150
assert warrior.is_alive
assert tanker.max_hp == 220
assert assassin.speed == 40
assert mage.max_mana == 150

print("\nALL TESTS PASSED!")
