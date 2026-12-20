
import pygame


class StatBar:

    def __init__(self, x, y, width, height,
                 label, max_value, color):

        self.rect = pygame.Rect(
            x, y, width, height
        )

        self.label = label
        self.max_value = max_value
        self.color = color

        self.current_value = 0.0
        self.target_value = 0

        self.font = pygame.font.Font(
            None, 22
        )

    def set_value(self, value):

        self.target_value = max(
            0, min(value, self.max_value)
        )

    def update(self, dt):

        self.current_value += (
            self.target_value
            - self.current_value
        ) * min(1.0, dt * 6)

    def draw(self, surface):

        # Background track
        pygame.draw.rect(
            surface,
            (35, 45, 60),
            self.rect,
            border_radius=4
        )

        ratio = (
            self.current_value
            / self.max_value
        )

        fill_width = int(
            self.rect.width * ratio
        )

        if fill_width > 0:

            fill_rect = pygame.Rect(
                self.rect.x,
                self.rect.y,
                fill_width,
                self.rect.height
            )

            pygame.draw.rect(
                surface,
                self.color,
                fill_rect,
                border_radius=4
            )

        # Border
        pygame.draw.rect(
            surface,
            (95, 105, 125),
            self.rect,
            width=1,
            border_radius=4
        )

        # Stat name
        label = self.font.render(
            self.label,
            True,
            (220, 225, 235)
        )

        surface.blit(
            label,
            (
                self.rect.x,
                self.rect.y - 22
            )
        )

        # Stat value
        value = self.font.render(
            str(self.target_value),
            True,
            (235, 235, 240)
        )

        surface.blit(
            value,
            value.get_rect(
                topright=(
                    self.rect.right,
                    self.rect.y - 22
                )
            )
        )
    
