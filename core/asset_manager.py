
import pygame

from pathlib import Path


class AssetManager:

    def __init__(self):

        self.base_path = (
            Path(__file__).resolve().parent.parent
        )

        self.assets_path = self.base_path / "assets"

        self.image_cache = {}

    def load_image(self, relative_path, size=None):

        key = (str(relative_path), size)

        # Return cached image
        if key in self.image_cache:
            return self.image_cache[key]

        image_path = self.assets_path / relative_path

        try:

            image = pygame.image.load(
                str(image_path)
            ).convert_alpha()

            if size is not None:

                image = pygame.transform.smoothscale(
                    image, size
                )

        except (FileNotFoundError, pygame.error):

            print(f"Missing or invalid asset: {image_path}")

            image = self.create_placeholder(
                size or (300, 400)
            )

        self.image_cache[key] = image

        return image

    def load_character(self, class_type, size=None):

        relative_path = (
            f"characters/{class_type}/artwork.png"
        )

        return self.load_image(
            relative_path, size
        )

    def create_placeholder(self, size):

        surface = pygame.Surface(
            size, pygame.SRCALPHA
        )

        surface.fill((25, 32, 45, 255))

        pygame.draw.rect(
            surface,
            (180, 150, 90),
            surface.get_rect(),
            width=2
        )

        font = pygame.font.Font(None, 24)

        text = font.render(
            "ARTWORK PENDING",
            True,
            (200, 180, 140)
        )

        text_rect = text.get_rect(
            center=surface.get_rect().center
        )

        surface.blit(text, text_rect)

        return surface

    def clear_cache(self):

        self.image_cache.clear()
