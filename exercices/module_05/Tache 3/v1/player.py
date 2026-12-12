import pygame
from settings import (
    PLAYER_SIZE, PLAYER_SPEED, BLUE,
    SCREEN_WIDTH, SCREEN_HEIGHT,
    GRAVITY, JUMP_STRENGTH
)


class Player:
    def __init__(self):
        self.rect = pygame.Rect(
            SCREEN_WIDTH // 2 - PLAYER_SIZE // 2,
            SCREEN_HEIGHT - PLAYER_SIZE,
            PLAYER_SIZE,
            PLAYER_SIZE
        )

        self.velocity_y = 0
        self.on_ground = True
        self.facing = 1

    def jump(self):
        if self.on_ground:
            self.velocity_y = JUMP_STRENGTH
            self.on_ground = False

    def handle_movement(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= PLAYER_SPEED
            self.facing = -1

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += PLAYER_SPEED
            self.facing = 1

        self.rect.clamp_ip(
            pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        )

    def update(self, dt):
        self.velocity_y += GRAVITY * dt
        self.rect.y += self.velocity_y * dt

        if self.rect.bottom >= SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
            self.velocity_y = 0
            self.on_ground = True

    def draw(self, screen):
        pygame.draw.rect(screen, BLUE, self.rect)