
from data.character_data import CHARACTER_CLASSES


class Character:

    def __init__(self, name, class_type):

        class_type = class_type.lower()

        if class_type not in CHARACTER_CLASSES:
            raise ValueError(
                f"Invalid character class: {class_type}"
            )

        data = CHARACTER_CLASSES[class_type]

        # Basic information
        self.name = name
        self.class_type = class_type
        self.class_name = data["name"]
        self.title = data["title"]
        self.description = data["description"]

        # Character statistics
        self.max_hp = data["hp"]
        self.hp = self.max_hp

        self.attack = data["attack"]
        self.defense = data["defense"]
        self.speed = data["speed"]

        self.max_mana = data["mana"]
        self.mana = self.max_mana

        self.critical = data["critical"]

        # Special ability
        self.skill = data["skill"]
        self.color = data["color"]

        # Progression
        self.level = 1
        self.exp = 0
        self.exp_to_next_level = 100

    @property
    def is_alive(self):

        return self.hp > 0

    def take_damage(self, amount):

        amount = max(0, int(amount))

        previous_hp = self.hp

        self.hp = max(0, self.hp - amount)

        return previous_hp - self.hp

    def heal(self, amount):

        amount = max(0, int(amount))

        if not self.is_alive:
            return 0

        previous_hp = self.hp

        self.hp = min(
            self.max_hp,
            self.hp + amount
        )

        return self.hp - previous_hp

    def restore_mana(self, amount):

        amount = max(0, int(amount))

        self.mana = min(
            self.max_mana,
            self.mana + amount
        )

    def reset(self):

        self.hp = self.max_hp
        self.mana = self.max_mana

    def get_stats(self):

        return {
            "HP": self.hp,
            "ATK": self.attack,
            "DEF": self.defense,
            "SPD": self.speed,
            "MP": self.mana,
            "CRIT": self.critical
        }
