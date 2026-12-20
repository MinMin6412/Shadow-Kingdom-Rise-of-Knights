import random


class TeamManager:

    MAX_TEAM_SIZE = 1

    AVAILABLE_CLASSES = (
        "warrior",
        "tanker",
        "assassin",
        "mage"
    )

    def __init__(self):

        self.player_team = []
        self.enemy_team = []

    def create_member(self, name, class_type):

        name = name.strip()

        if not name:
            raise ValueError("Hero name is required.")

        if class_type not in self.AVAILABLE_CLASSES:
            raise ValueError("Invalid character class.")

        return {
            "name": name,
            "class_type": class_type,
            "level": 1
        }

    def set_main_hero(self, name, class_type):

        hero = self.create_member(name, class_type)

        self.player_team = [hero]

        return hero

    def add_companion(self, name, class_type):

        if not self.player_team:
            return False

        if len(self.player_team) >= self.MAX_TEAM_SIZE:
            return False

        companion = self.create_member(
            name,
            class_type
        )

        self.player_team.append(companion)

        return True

    def remove_companion(self, index):

        if 0 < index < len(self.player_team):

            self.player_team.pop(index)

            return True

        return False

    def generate_enemy_team(self):

        enemy_names = [
            "Dark Knight",
            "Shadow Guard",
            "Night Reaper",
            "Frost Witch",
            "Iron Revenant",
            "Void Hunter"
        ]

        self.enemy_team = []

        selected_names = random.sample(
            enemy_names,
            self.MAX_TEAM_SIZE
        )

        for name in selected_names:

            class_type = random.choice(
                self.AVAILABLE_CLASSES
            )

            enemy = self.create_member(
                name,
                class_type
            )

            self.enemy_team.append(enemy)

        return self.enemy_team

    def is_team_ready(self):

        return (
            len(self.player_team)
            == self.MAX_TEAM_SIZE
        )

    def reset(self):

        self.player_team.clear()
        self.enemy_team.clear()