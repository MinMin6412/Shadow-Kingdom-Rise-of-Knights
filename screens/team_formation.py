import pygame

from settings import SCREEN_WIDTH, SCREEN_HEIGHT
from data.character_data import CHARACTER_CLASSES

from core.asset_manager import AssetManager

from ui.button import Button
from ui.fonts import load_font
from ui.text_effects import metallic_text


class TeamFormation:

    def __init__(self, game):

        self.game = game
        self.team = game.team_manager

        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT

        self.gold = (220, 185, 115)
        self.white = (240, 240, 245)
        self.dark = (10, 15, 25)

        self.classes = list(CHARACTER_CLASSES.keys())

        self.title_font = load_font(
            "Cinzel-Bold.ttf", 42
        )

        self.heading_font = load_font(
            "Cinzel-Bold.ttf", 25
        )

        self.button_font = load_font(
            "Cinzel-Bold.ttf", 18
        )

        self.text_font = pygame.font.Font(None, 26)
        self.small_font = pygame.font.Font(None, 22)

        self.title = metallic_text(
            self.title_font,
            "ASSEMBLE YOUR TEAM"
        )

        self.message = "Three heroes. One destiny."

        # Create default companions
        if len(self.team.player_team) == 1:

            self.team.add_companion(
                "Guardian", "tanker"
            )

            self.team.add_companion(
                "Luna", "mage"
            )

        # Load character artwork once
        self.assets = AssetManager()
        self.artworks = {}

        for class_type in self.classes:

            original = self.assets.load_character(
                class_type
            )

            scale = min(
                250 / original.get_width(),
                290 / original.get_height()
            )

            size = (
                max(1, int(original.get_width() * scale)),
                max(1, int(original.get_height() * scale))
            )

            self.artworks[class_type] = (
                pygame.transform.smoothscale(
                    original, size
                )
            )

        # Card layout
        self.cards = [
            pygame.Rect(55, 125, 370, 475),
            pygame.Rect(455, 125, 370, 475),
            pygame.Rect(855, 125, 370, 475)
        ]

        # Companion buttons
        self.change_buttons = []

        for index in (1, 2):

            card = self.cards[index]

            button = Button(
                card.x + 45,
                card.bottom - 60,
                280,
                42,
                "CHANGE CLASS",
                self.button_font
            )

            self.change_buttons.append(button)

        self.back_button = Button(
            55, 650, 180, 45,
            "BACK",
            self.button_font
        )

        self.battle_button = Button(
            945, 650, 280, 45,
            "START BATTLE",
            self.button_font
        )

        self.hover_amounts = [0.0, 0.0, 0.0]

        self.enemy_generated = False

    def change_companion(self, index):

        member = self.team.player_team[index]

        current_class = member["class_type"]

        current_index = self.classes.index(
            current_class
        )

        next_index = (
            current_index + 1
        ) % len(self.classes)

        new_class = self.classes[next_index]

        self.team.player_team[index] = (
            self.team.create_member(
                member["name"],
                new_class
            )
        )

        self.team.enemy_team.clear()
        self.enemy_generated = False

        self.game.audio.play_sound("click")

        self.message = (
            f"{member['name']} changed to "
            f"{new_class.upper()}"
        )


    def start_battle(self):

        if not self.team.is_team_ready():

            self.message = "Your team is incomplete."

            return

        if self.game.transition.active:
            return

        self.game.audio.play_sound("click")
        from screens.world_map import WorldMap
        self.game.change_screen(WorldMap)

    def handle_event(self, event):

        if self.back_button.is_clicked(event):

            self.game.audio.play_sound("click")

            from screens.character_creation import (
                CharacterCreation
            )

            self.game.change_screen(
                CharacterCreation
            )

            return

        for index, button in enumerate(
            self.change_buttons, start=1
        ):

            if button.is_clicked(event):

                self.change_companion(index)

                return

        if self.battle_button.is_clicked(event):

            self.start_battle()


    def update(self, dt):

        mouse_pos = pygame.mouse.get_pos()

        self.back_button.update(mouse_pos, dt)

        self.battle_button.update(mouse_pos, dt)

        for button in self.change_buttons:

            button.update(mouse_pos, dt)

        # Smooth card hover animation
        for index, card in enumerate(self.cards):

            target = (
                1.0
                if card.collidepoint(mouse_pos)
                else 0.0
            )

            self.hover_amounts[index] += (
                target - self.hover_amounts[index]
            ) * min(dt * 8, 1.0)

    def draw_centered(
        self, screen, text, font, color, x, y
    ):

        surface = font.render(
            text, True, color
        )

        rect = surface.get_rect(
            center=(x, y)
        )

        screen.blit(surface, rect)


    def draw_card(self, screen, index):

        card = self.cards[index]

        member = self.team.player_team[index]

        class_type = member["class_type"]

        data = CHARACTER_CLASSES[class_type]

        artwork = self.artworks[class_type]

        hover = self.hover_amounts[index]

        # Animated card background
        background = (
            int(18 + hover * 12),
            int(27 + hover * 12),
            int(44 + hover * 15)
        )

        pygame.draw.rect(
            screen,
            background,
            card,
            border_radius=10
        )

        # Class border
        border_color = (
            self.gold if index == 0
            else data["color"]
        )

        pygame.draw.rect(
            screen,
            border_color,
            card,
            width=2,
            border_radius=10
        )

        # Card role
        roles = [
            "MAIN HERO",
            "COMPANION I",
            "COMPANION II"
        ]

        self.draw_centered(
            screen,
            roles[index],
            self.button_font,
            self.gold,
            card.centerx,
            card.y + 22
        )

        # Character artwork
        artwork_rect = artwork.get_rect(
            center=(
                card.centerx,
                card.y + 185
            )
        )

        screen.blit(artwork, artwork_rect)

        # Character class
        self.draw_centered(
            screen,
            class_type.upper(),
            self.heading_font,
            data["color"],
            card.centerx,
            card.y + 345
        )

        # Character name
        self.draw_centered(
            screen,
            member["name"],
            self.text_font,
            self.white,
            card.centerx,
            card.y + 375
        )

        # Character statistics
        stats = (
            f"HP {data['hp']}  |  "
            f"ATK {data['attack']}  |  "
            f"DEF {data['defense']}"
        )

        self.draw_centered(
            screen,
            stats,
            self.small_font,
            self.white,
            card.centerx,
            card.y + 398
        )

        # Main hero cannot be changed here
        if index == 0:

            self.draw_centered(
                screen,
                "TEAM LEADER",
                self.button_font,
                self.gold,
                card.centerx,
                card.bottom - 39
            )

    def draw(self, screen):

        screen.fill(self.dark)

        # Screen title
        screen.blit(
            self.title,
            self.title.get_rect(
                center=(self.width // 2, 45)
            )
        )

        # Subtitle
        self.draw_centered(
            screen,
            "Choose your companions",
            self.text_font,
            self.white,
            self.width // 2,
            90
        )

        # Draw all three cards
        for index in range(
            len(self.team.player_team)
        ):

            self.draw_card(screen, index)

        # Draw companion buttons
        for button in self.change_buttons:

            button.draw(screen)

        # Calculate total team HP
        total_hp = sum(
            CHARACTER_CLASSES[
                member["class_type"]
            ]["hp"]

            for member in self.team.player_team
        )

        team_info = (
            f"TEAM: {len(self.team.player_team)}/3"
            f"     |     TOTAL HP: {total_hp}"
        )

        self.draw_centered(
            screen,
            team_info,
            self.text_font,
            self.gold,
            self.width // 2,
            625
        )

        # Status message
        message_color = (
            (100, 220, 150)
            if self.enemy_generated
            else self.white
        )

        self.draw_centered(
            screen,
            self.message,
            self.small_font,
            message_color,
            self.width // 2,
            672
        )

        # Navigation buttons
        self.back_button.draw(screen)

        self.battle_button.draw(screen)