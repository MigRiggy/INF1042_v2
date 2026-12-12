
import pygame
from settings import YELLOW, SCREEN_WIDTH, SCREEN_HEIGHT


class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__()

        self.image = pygame.Surface((14, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, YELLOW, (0, 0, 14, 8))

        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 9 * direction

    def update(self):
        self.rect.x += self.speed

        if self.rect.right < 0 or self.rect.left > SCREEN_WIDTH:
            self.kill()


class EnemyProjectile(pygame.sprite.Sprite):
    def __init__(self, x, y, target_x, target_y, speed=4):
        super().__init__()

        self.image = pygame.Surface((14, 14), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (255, 75, 65), (7, 7), 7)
        pygame.draw.circle(self.image, (255, 180, 80), (7, 7), 3)

        self.rect = self.image.get_rect(center=(x, y))

        direction = pygame.math.Vector2(
            target_x - x,
            target_y - y
        )

        if direction.length() != 0:
            direction = direction.normalize()

        self.velocity = direction * speed

    def update(self):
        self.rect.x += round(self.velocity.x)
        self.rect.y += round(self.velocity.y)

        if (
            self.rect.right < 0
            or self.rect.left > SCREEN_WIDTH
            or self.rect.bottom < 0
            or self.rect.top > SCREEN_HEIGHT
        ):
            self.kill()
