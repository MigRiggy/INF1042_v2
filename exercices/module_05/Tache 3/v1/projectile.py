import pygame
from settings import (
    YELLOW, PROJECTILE_SIZE,
    PROJECTILE_SPEED, SCREEN_WIDTH
)


class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__()

        self.image = pygame.Surface(
            (PROJECTILE_SIZE, PROJECTILE_SIZE)
        )
        self.image.fill(YELLOW)

        self.rect = self.image.get_rect(center=(x, y))
        self.direction = direction

    def update(self, dt):
        self.rect.x += self.direction * PROJECTILE_SPEED * dt

        if self.rect.right < 0 or self.rect.left > SCREEN_WIDTH:
            self.kill()