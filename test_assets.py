
import pygame

from core.asset_manager import AssetManager
from data.character_data import CHARACTER_CLASSES


pygame.init()

WIDTH = 1200
HEIGHT = 700

screen = pygame.display.set_mode(
    (WIDTH, HEIGHT)
)

pygame.display.set_caption(
    "Shadow Kingdom - Asset Test"
)

clock = pygame.time.Clock()

assets = AssetManager()

title_font = pygame.font.SysFont(
    "serif", 40, bold=True
)

name_font = pygame.font.SysFont(
    "serif", 24, bold=True
)

small_font = pygame.font.Font(None, 22)


class_types = [
    "warrior",
    "tanker",
    "assassin",
    "mage"
]

character_images = {}

for class_type in class_types:

    character_images[class_type] = (
        assets.load_character(
            class_type,
            (250, 380)
        )
    )


# Verify that image caching works
assert assets.load_character(
    "warrior", (250, 380)
) is character_images["warrior"]

print("ASSET CACHE TEST PASSED!")


running = True

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

    screen.fill((10, 15, 25))

    title = title_font.render(
        "HEROES OF THE KINGDOM",
        True,
        (220, 190, 130)
    )

    screen.blit(
        title,
        title.get_rect(
            center=(WIDTH // 2, 65)
        )
    )

    for index, class_type in enumerate(class_types):

        x = 55 + index * 280
        y = 130

        data = CHARACTER_CLASSES[class_type]

        image = character_images[class_type]

        card_rect = pygame.Rect(
            x - 8,
            y - 8,
            266,
            510
        )

        pygame.draw.rect(
            screen,
            (20, 28, 42),
            card_rect,
            border_radius=8
        )

        pygame.draw.rect(
            screen,
            data["color"],
            card_rect,
            width=2,
            border_radius=8
        )

        screen.blit(image, (x, y))

        name = name_font.render(
            data["name"].upper(),
            True,
            data["color"]
        )

        screen.blit(
            name,
            name.get_rect(
                center=(x + 125, y + 415)
            )
        )

        stats = small_font.render(
            f"HP {data['hp']}  |  ATK {data['attack']}",
            True,
            (220, 220, 220)
        )

        screen.blit(
            stats,
            stats.get_rect(
                center=(x + 125, y + 452)
            )
        )

        skill = small_font.render(
            data["skill"],
            True,
            (160, 170, 190)
        )

        screen.blit(
            skill,
            skill.get_rect(
                center=(x + 125, y + 480)
            )
        )

    pygame.display.flip()

    clock.tick(60)


pygame.quit()
