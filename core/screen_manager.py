
class ScreenManager:

    def __init__(self):

        self.screens = {}
        self.current_screen = None
        self.current_name = None

        self.game_data = {}

    def add_screen(self, name, screen):

        self.screens[name] = screen

    def change_screen(self, name):

        if name not in self.screens:
            raise ValueError(
                f"Screen '{name}' not found"
            )

        self.current_screen = self.screens[name]
        self.current_name = name

        print(f"Screen changed to: {name}")

    def handle_event(self, event):

        if self.current_screen is not None:

            self.current_screen.handle_event(event)

    def update(self, dt):

        if self.current_screen is not None:

            self.current_screen.update(dt)

    def draw(self, surface):

        if self.current_screen is not None:

            self.current_screen.draw(surface)
