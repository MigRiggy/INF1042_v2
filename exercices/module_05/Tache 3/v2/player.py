import pygame
from settings import (
    PLAYER_SIZE, PLAYER_SPEED, BLUE,
    SCREEN_WIDTH, SCREEN_HEIGHT
)


class Player:
    def __init__(self):
        self.rect = pygame.Rect(
            40, 40, PLAYER_SIZE, PLAYER_SIZE
        )
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

    def handle_movement(self, dt):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= PLAYER_SPEED * dt
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += PLAYER_SPEED * dt
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= PLAYER_SPEED * dt
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += PLAYER_SPEED * dt

        self.rect.x = round(self.x)
        self.rect.y = round(self.y)

        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

    def draw(self, screen):
        pygame.draw.rect(screen, BLUE, self.rect)
