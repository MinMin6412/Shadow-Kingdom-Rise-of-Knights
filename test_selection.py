
import pygame

from core.asset_manager import AssetManager
from data.character_data import CHARACTER_CLASSES
from ui.character_card import CharacterCard
from ui.stat_bar import StatBar


pygame.init()

WIDTH = 1200
HEIGHT = 700

screen = pygame.display.set_mode(
    (WIDTH, HEIGHT)
)

pygame.display.set_caption(
    "Shadow Kingdom - Character Selection Test"
)

clock = pygame.time.Clock()
assets = AssetManager()

title_font = pygame.font.SysFont(
    "serif", 40, bold=True
)

button_font = pygame.font.SysFont(
    "serif", 22, bold=True
)

small_font = pygame.font.Font(None, 24)

class_types = [
    "warrior",
    "tanker",
    "assassin",
    "mage"
]

cards = []

# Create character cards
for index, class_type in enumerate(class_types):

    card = CharacterCard(
        x=55 + index * 280,
        y=110,
        width=250,
        height=430,
        class_type=class_type,
        data=CHARACTER_CLASSES[class_type],
        assets=assets
    )

    cards.append(card)


selected_class = None

stat_bars = {

    "hp": StatBar(
        55, 575, 195, 10,
        "HP", 220, (65, 180, 110)
    ),

    "attack": StatBar(
        278, 575, 195, 10,
        "ATTACK", 50, (220, 100, 75)
    ),

    "defense": StatBar(
        501, 575, 195, 10,
        "DEFENSE", 50, (210, 175, 90)
    ),

    "speed": StatBar(
        724, 575, 195, 10,
        "SPEED", 40, (165, 110, 220)
    ),

    "mana": StatBar(
        947, 575, 195, 10,
        "MANA", 150, (70, 145, 235)
    )
}

confirm_rect = pygame.Rect(
    855, 620, 290, 50
)

back_rect = pygame.Rect(
    55, 620, 160, 50
)

message = "Choose a hero to begin."


def draw_button(rect, label, enabled=True):

    hovered = rect.collidepoint(
        pygame.mouse.get_pos()
    )

    if not enabled:
        color = (35, 40, 50)

    elif hovered:
        color = (100, 80, 42)

    else:
        color = (45, 42, 36)

    pygame.draw.rect(
        screen,
        color,
        rect,
        border_radius=6
    )

    pygame.draw.rect(
        screen,
        (210, 175, 105)
        if enabled else (80, 85, 95),
        rect,
        width=2,
        border_radius=6
    )

    text = button_font.render(
        label,
        True,
        (240, 220, 180)
        if enabled else (120, 125, 135)
    )

    screen.blit(
        text,
        text.get_rect(center=rect.center)
    )


running = True

while running:

    dt = clock.tick(60) / 1000.0

    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

        for card in cards:

            if card.handle_event(event):

                selected_class = card.class_type
                data = CHARACTER_CLASSES[selected_class]

                for key, bar in stat_bars.items():
                    bar.set_value(data[key])

                for other_card in cards:

                    other_card.selected = (
                        other_card.class_type
                        == selected_class
                    )

                message = (
                    f"{selected_class.upper()} selected"
                )

                print(message)

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                if back_rect.collidepoint(event.pos):
                    running = False

                if confirm_rect.collidepoint(event.pos):

                    if selected_class is not None:

                        message = (
                            f"{selected_class.upper()} "
                            "CONFIRMED!"
                        )

                        print(message)

    # Update character cards
    for card in cards:
        card.update(mouse_pos, dt)

    for bar in stat_bars.values():
        bar.update(dt)

    # Draw background
    screen.fill((10, 15, 25))

    # Draw title
    title = title_font.render(
        "CHOOSE YOUR HERO",
        True,
        (230, 200, 140)
    )

    screen.blit(
        title,
        title.get_rect(
            center=(WIDTH // 2, 50)
        )
    )

    # Draw character cards
    for card in cards:
        card.draw(screen)

    
    # Draw animated stat bars

    if selected_class is not None:

        for bar in stat_bars.values():
            bar.draw(screen)

        data = CHARACTER_CLASSES[selected_class]

        skill_text = small_font.render(
            f"Special Ability: {data['skill']}",
            True,
            (230, 195, 120)
        )

        screen.blit(
            skill_text,
            skill_text.get_rect(
                center=(WIDTH // 2, 602)
            )
        )

    # Draw buttons
    draw_button(back_rect, "BACK")

    draw_button(
        confirm_rect,
        "CONFIRM SELECTION",
        selected_class is not None
    )

    # Draw status message
    status = small_font.render(
        message,
        True,
        (230, 195, 120)
    )

    screen.blit(
        status,
        status.get_rect(
            center=(WIDTH // 2, 645)
        )
    )

    # FPS performance counter
    fps_text = small_font.render(
        f"FPS: {clock.get_fps():.1f}",
        True,
        (100, 255, 150)
    )

    screen.blit(
        fps_text,
        (WIDTH - 110, 10)
    )
    pygame.display.flip()
    clock.tick(60)


pygame.quit()
