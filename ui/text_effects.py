
import pygame


def metallic_text(font, text):

    mask = font.render(
        text, True, (255, 255, 255)
    )

    width, height = mask.get_size()

    gradient = pygame.Surface(
        (width, height),
        pygame.SRCALPHA
    )

    top_color = (255, 235, 170)
    bottom_color = (150, 95, 35)

    for y in range(height):

        ratio = y / max(height - 1, 1)

        color = tuple(
            int(a + (b - a) * ratio)
            for a, b in zip(
                top_color, bottom_color
            )
        )

        pygame.draw.line(
            gradient,
            (*color, 255),
            (0, y),
            (width - 1, y)
        )

    gradient.blit(
        mask,
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT
    )

    return gradient
