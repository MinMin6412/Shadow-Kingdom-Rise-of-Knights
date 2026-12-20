class TargetManager:

    def __init__(self, enemy_team):

        self.enemy_team = enemy_team
        self.selected_target = None
        self.hovered_target = None

        self.get_selected_target()

    def get_selected_target(self):

        if (
            self.selected_target is None
            or not self.selected_target["alive"]
        ):

            self.selected_target = next(
                (
                    f for f in self.enemy_team
                    if f["alive"]
                ),
                None
            )

        return self.selected_target

    def select_target(self, fighter):

        if fighter["alive"] and any(
            f is fighter
            for f in self.enemy_team
        ):

            self.selected_target = fighter

            return True

        return False

    def is_selected(self, fighter):

        return (
            fighter is self.get_selected_target()
            and fighter["alive"]
        )