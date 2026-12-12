
import pygame
from settings import RED
from projectile import EnemyProjectile


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, left_limit, right_limit, speed=2, fire_delay=120):
        super().__init__()

        self.image = pygame.Surface((36, 34), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))

        self.left_limit = left_limit
        self.right_limit = right_limit
        self.speed = speed

        self.fire_delay = fire_delay
        self.shoot_timer = fire_delay // 2

    def draw_enemy(self):
        self.image.fill((0, 0, 0, 0))

        pygame.draw.ellipse(self.image, (40, 180, 75), (1, 8, 34, 25))
        pygame.draw.ellipse(self.image, (75, 220, 100), (5, 4, 26, 18))

        pygame.draw.circle(self.image, (255, 255, 255), (12, 17), 5)
        pygame.draw.circle(self.image, (255, 255, 255), (25, 17), 5)

        pygame.draw.circle(self.image, (25, 35, 25), (13, 18), 2)
        pygame.draw.circle(self.image, (25, 35, 25), (24, 18), 2)

        pygame.draw.arc(self.image, (25, 70, 35), (13, 19, 12, 9), 0, 3.14, 2)

    def update(self, player=None, enemy_projectiles=None):
        self.rect.x += self.speed

        if self.rect.left <= self.left_limit:
            self.rect.left = self.left_limit
            self.speed = abs(self.speed)

        elif self.rect.right >= self.right_limit:
            self.rect.right = self.right_limit
            self.speed = -abs(self.speed)

        self.draw_enemy()

        if player is not None and enemy_projectiles is not None:
            self.shoot_timer -= 1

            if self.shoot_timer <= 0:
                shot = EnemyProjectile(
                    self.rect.centerx,
                    self.rect.centery,
                    player.rect.centerx,
                    player.rect.centery,
                    speed=4
                )

                enemy_projectiles.add(shot)
                self.shoot_timer = self.fire_delay
