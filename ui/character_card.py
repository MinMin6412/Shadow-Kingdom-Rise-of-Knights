
import pygame
import math


class CharacterCard:

    def __init__(self, x, y, width, height,
                 class_type, data, assets):

        self.rect = pygame.Rect(
            x, y, width, height
        )

        self.class_type = class_type
        self.data = data
        self.color = data["color"]

        self.selected = False
        self.hovered = False

        # Animation variables
        self.animation_time = 0.0
        self.float_offset = 0.0
        self.scale = 1.0
        self.target_scale = 1.0

        # Different animation phase for each hero
        self.phase = x * 0.01

        self.image = assets.load_character(
            class_type,
            (width - 36, height - 140)
        )

        # Pre-cache scaled character images
        self.image_cache = {}

        for i in range(100, 106):

            scale = i / 100

            new_width = int(
                self.image.get_width() * scale
            )

            new_height = int(
                self.image.get_height() * scale
            )

            self.image_cache[i] = (
                pygame.transform.smoothscale(
                    self.image,
                    (new_width, new_height)
                )
            )

        self.name_font = pygame.font.SysFont(
            "serif", 25, bold=True
        )

        self.stats_font = pygame.font.Font(
            None, 22
        )

    def update(self, mouse_pos, dt=1 / 60):

        self.animation_time += dt

        self.hovered = self.rect.collidepoint(
            mouse_pos
        )

        # Floating animation
        self.float_offset = math.sin(
            self.animation_time * 1.5 + self.phase
        ) * 4

        # Target image scale
        if self.selected:
            self.target_scale = 1.05

        elif self.hovered:
            self.target_scale = 1.03

        else:
            self.target_scale = 1.0

        # Smooth interpolation
        self.scale += (
            self.target_scale - self.scale
        ) * min(1.0, dt * 8)

    def handle_event(self, event):

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                return self.rect.collidepoint(
                    event.pos
                )

        return False

    def draw_glow(self, surface):

        pulse = (
            math.sin(self.animation_time * 3)
            + 1
        ) / 2

        glow_alpha = int(30 + pulse * 65)

        glow = pygame.Surface(
            (
                self.rect.width + 30,
                self.rect.height + 30
            ),
            pygame.SRCALPHA
        )

        inner_rect = pygame.Rect(
            15, 15,
            self.rect.width,
            self.rect.height
        )

        for i in range(12, 0, -2):

            pygame.draw.rect(
                glow,
                (235, 195, 110, glow_alpha // 3),
                inner_rect.inflate(i * 2, i * 2),
                width=3,
                border_radius=12
            )

        surface.blit(
            glow,
            (self.rect.x - 15,
             self.rect.y - 15)
        )

    def draw(self, surface):

        if self.selected:

            background = (42, 37, 30)
            border_color = (235, 195, 110)

            self.draw_glow(surface)

        elif self.hovered:

            background = (32, 44, 65)
            border_color = (220, 225, 235)

        else:

            background = (18, 26, 40)
            border_color = self.color

        # Card background
        pygame.draw.rect(
            surface,
            background,
            self.rect,
            border_radius=10
        )

        # Card border
        pygame.draw.rect(
            surface,
            border_color,
            self.rect,
            width=3 if self.selected else 2,
            border_radius=10
        )

        # Use cached image instead of scaling
        scale_key = max(
            100,
            min(105, round(self.scale * 100))
        )

        animated_image = self.image_cache[scale_key]

        image_rect = animated_image.get_rect(
            midtop=(
                self.rect.centerx,
                int(
                    self.rect.y + 14
                    + self.float_offset
                )
            )
        )

        surface.blit(
            animated_image,
            image_rect
        )

        # Character name
        name = self.name_font.render(
            self.data["name"].upper(),
            True,
            self.color
        )

        surface.blit(
            name,
            name.get_rect(
                center=(
                    self.rect.centerx,
                    self.rect.bottom - 82
                )
            )
        )

        # Character stats
        stats = self.stats_font.render(
            f"HP {self.data['hp']}  |  "
            f"ATK {self.data['attack']}",
            True,
            (220, 225, 235)
        )

        surface.blit(
            stats,
            stats.get_rect(
                center=(
                    self.rect.centerx,
                    self.rect.bottom - 53
                )
            )
        )

        # Selection label
        status = (
            "SELECTED"
            if self.selected
            else "SELECT HERO"
        )

        status_color = (
            (235, 195, 110)
            if self.selected
            else (150, 160, 180)
        )

        label = self.stats_font.render(
            status,
            True,
            status_color
        )

        surface.blit(
            label,
            label.get_rect(
                center=(
                    self.rect.centerx,
                    self.rect.bottom - 23
                )
            )
        )

        # Selected diamond indicator
        if self.selected:

            cx = self.rect.centerx
            cy = self.rect.y + 12

            pygame.draw.polygon(
                surface,
                (255, 215, 140),
                [
                    (cx, cy - 6),
                    (cx + 6, cy),
                    (cx, cy + 6),
                    (cx - 6, cy)
                ]
            )
