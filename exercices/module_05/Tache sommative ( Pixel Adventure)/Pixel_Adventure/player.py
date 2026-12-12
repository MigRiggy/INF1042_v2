
import pygame
from settings import PLAYER_SPEED, GRAVITY, JUMP_STRENGTH, SCREEN_WIDTH


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.Surface((42, 52), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))

        self.velocity_y = 0
        self.on_ground = False
        self.jump_buffer = 0
        self.coyote_time = 0
        self.lives = 3
        self.invulnerability = 0
        self.facing = 1

        self.draw_character()

    def draw_character(self):
        self.image.fill((0, 0, 0, 0))

        pygame.draw.ellipse(self.image, (40, 35, 30), (7, 43, 13, 8))
        pygame.draw.ellipse(self.image, (40, 35, 30), (23, 43, 13, 8))

        pygame.draw.rect(self.image, (45, 75, 160), (9, 27, 25, 18))
        pygame.draw.rect(self.image, (35, 55, 120), (9, 40, 25, 5))

        pygame.draw.rect(self.image, (230, 170, 115), (4, 28, 7, 15))
        pygame.draw.rect(self.image, (230, 170, 115), (32, 28, 7, 15))

        pygame.draw.circle(self.image, (230, 170, 115), (21, 16), 12)
        pygame.draw.arc(self.image, (75, 40, 25), (9, 4, 24, 19), 3.14, 6.28, 6)

        eye_x = 17 if self.facing == -1 else 25
        pygame.draw.circle(self.image, (30, 30, 30), (eye_x, 16), 2)

        pygame.draw.rect(self.image, (110, 65, 35), (10, 2, 23, 7))
        pygame.draw.rect(self.image, (110, 65, 35), (8, 6, 7, 9))

    def update(self, platforms):
        keys = pygame.key.get_pressed()
        dx = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -PLAYER_SPEED
            self.facing = -1

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = PLAYER_SPEED
            self.facing = 1

        self.draw_character()

        self.rect.x += dx
        self.rect.left = max(0, self.rect.left)
        self.rect.right = min(SCREEN_WIDTH, self.rect.right)

        if self.on_ground:
            self.coyote_time = 8
        elif self.coyote_time > 0:
            self.coyote_time -= 1

        if self.jump_buffer > 0:
            self.jump_buffer -= 1

        if self.jump_buffer > 0 and self.coyote_time > 0:
            self.velocity_y = JUMP_STRENGTH
            self.on_ground = False
            self.coyote_time = 0
            self.jump_buffer = 0

        old_bottom = self.rect.bottom

        self.velocity_y += GRAVITY
        self.velocity_y = min(self.velocity_y, 12)
        self.rect.y += int(self.velocity_y)

        self.on_ground = False

        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.velocity_y > 0 and old_bottom <= platform.rect.top + 8:
                    self.rect.bottom = platform.rect.top
                    self.velocity_y = 0
                    self.on_ground = True

                elif self.velocity_y < 0:
                    self.rect.top = platform.rect.bottom
                    self.velocity_y = 0

        if self.invulnerability > 0:
            self.invulnerability -= 1

    def jump(self):
        self.jump_buffer = 10

    def take_damage(self):
        if self.invulnerability == 0:
            self.lives -= 1
            self.invulnerability = 90
            return True

        return False
