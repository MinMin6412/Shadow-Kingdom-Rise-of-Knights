
import pygame
import random
import math

from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class Particle:

    def __init__(self):

        self.reset(initial=True)

    def reset(self, initial=False):

        # Position
        self.x = random.uniform(0, SCREEN_WIDTH)

        if initial:
            self.y = random.uniform(0, SCREEN_HEIGHT)
        else:
            self.y = SCREEN_HEIGHT + 10

        # Particle size
        self.radius = random.randint(1, 3)

        # Movement speed
        self.speed_y = random.uniform(15, 45)
        self.speed_x = random.uniform(-10, 10)

        # Animation
        self.phase = random.uniform(0, math.tau)
        self.time = 0.0

        # Color
        self.color = random.choice([
            (255, 190, 80),
            (255, 215, 130),
            (220, 150, 60),
            (255, 235, 180)
        ])

        self.alpha = 180

    def update(self, dt):

        self.time += dt

        # Move upward
        self.y -= self.speed_y * dt

        # Move sideways
        self.x += (
            self.speed_x
            + math.sin(self.time + self.phase) * 8
        ) * dt

        # Twinkling effect
        self.alpha = int(
            130 + 90 * math.sin(
                self.time * 2 + self.phase
            )
        )

        # Reset when outside the screen
        if (
            self.y < -10
            or self.x < -10
            or self.x > SCREEN_WIDTH + 10
        ):
            self.reset()

    def draw(self, surface):

        position = (
            int(self.x),
            int(self.y)
        )

        # Outer glow
        pygame.draw.circle(
            surface,
            (*self.color, self.alpha // 5),
            position,
            self.radius * 3
        )

        # Inner glow
        pygame.draw.circle(
            surface,
            (*self.color, self.alpha // 2),
            position,
            self.radius * 2
        )

        # Particle core
        pygame.draw.circle(
            surface,
            (*self.color, self.alpha),
            position,
            self.radius
        )

class ParticleSystem:

    def __init__(self, count=60):

        self.particles = [
            Particle()
            for _ in range(count)
        ]

        self.surface = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA
        )

    def update(self, dt):

        for particle in self.particles:
            particle.update(dt)

    def draw(self, screen):

        # Clear previous frame
        self.surface.fill((0, 0, 0, 0))

        # Draw all particles
        for particle in self.particles:
            particle.draw(self.surface)

        # Render particle layer
        screen.blit(self.surface, (0, 0))

