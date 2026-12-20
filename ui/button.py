
import pygame


class Button:

    def __init__(
        self, x, y, width, height, text, font
    ):

        self.rect = pygame.Rect(
            x, y, width, height
        )

        self.text = text
        self.font = font

        self.normal_color = (16, 21, 30)
        self.hover_color = (65, 53, 34)

        self.border_color = (110, 95, 65)
        self.hover_border = (235, 195, 110)

        self.text_color = (235, 220, 190)

        self.hovered = False
        self.hover_amount = 0.0
        self.animation_speed = 8.0

        self.text_surface = self.font.render(
            self.text, True, self.text_color
        )

    def lerp_color(self, start, end, amount):

        return tuple(
            int(a + (b - a) * amount)
            for a, b in zip(start, end)
        )

    def update(self, mouse_pos, dt=1 / 60):

        self.hovered = self.rect.collidepoint(
            mouse_pos
        )

        target = 1.0 if self.hovered else 0.0

        self.hover_amount += (
            target - self.hover_amount
        ) * min(self.animation_speed * dt, 1.0)

    def draw(self, screen):

        amount = self.hover_amount

        color = self.lerp_color(
            self.normal_color,
            self.hover_color,
            amount
        )

        border = self.lerp_color(
            self.border_color,
            self.hover_border,
            amount
        )

        # Glow effect
        if amount > 0.01:

            glow = pygame.Surface(
                (
                    self.rect.width + 24,
                    self.rect.height + 24
                ),
                pygame.SRCALPHA
            )

            for i in range(4):

                padding = i * 3

                glow_rect = pygame.Rect(
                    12 - padding,
                    12 - padding,
                    self.rect.width + padding * 2,
                    self.rect.height + padding * 2
                )

                alpha = int(
                    (55 - i * 12) * amount
                )

                pygame.draw.rect(
                    glow,
                    (235, 195, 110, alpha),
                    glow_rect,
                    width=2,
                    border_radius=5
                )

            screen.blit(
                glow,
                (self.rect.x - 12,
                 self.rect.y - 12)
            )

        # Button background
        pygame.draw.rect(
            screen,
            color,
            self.rect,
            border_radius=3
        )

        # Button border
        pygame.draw.rect(
            screen,
            border,
            self.rect,
            width=2,
            border_radius=3
        )

        # Button text
        text_rect = self.text_surface.get_rect(
            center=self.rect.center
        )

        screen.blit(
            self.text_surface,
            text_rect
        )

        # Decorative diamonds
        if amount > 0.1:

            diamond_color = self.lerp_color(
                color,
                self.hover_border,
                amount
            )

            for x in (
                self.rect.left + 18,
                self.rect.right - 18
            ):

                y = self.rect.centery

                pygame.draw.polygon(
                    screen,
                    diamond_color,
                    [
                        (x, y - 5),
                        (x + 5, y),
                        (x, y + 5),
                        (x - 5, y)
                    ]
                )

    def is_clicked(self, event):

        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )
