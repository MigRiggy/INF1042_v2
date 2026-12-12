
import pygame
from settings import SCREEN_WIDTH, BROWN
from enemy import Enemy
from collectible import Collectible


class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height=22):
        super().__init__()

        self.image = pygame.Surface((width, height))
        self.image.fill(BROWN)

        pygame.draw.rect(self.image, (65, 160, 65), (0, 0, width, 7))
        pygame.draw.rect(self.image, (95, 190, 75), (0, 0, width, 3))

        self.rect = self.image.get_rect(topleft=(x, y))


class Level:
    def __init__(self, number):
        self.number = number
        self.platforms = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()

        self.goal = pygame.Rect(820, 465, 45, 65)

        self.create_level()

    def get_difficulty(self):
        if self.number <= 3:
            return 2, 2, 160

        elif self.number <= 7:
            return 4, 3, 115

        elif self.number <= 11:
            return 6, 4, 85

        return 8, 5, 60

    def create_level(self):
        self.platforms.add(Platform(0, 555, SCREEN_WIDTH, 45))

        enemy_count, enemy_speed, fire_delay = self.get_difficulty()

        layouts = [
            [(130, 455, 170), (380, 365, 160), (620, 285, 170)],
            [(90, 470, 140), (290, 390, 150), (510, 320, 140), (700, 250, 150)],
            [(120, 440, 150), (350, 370, 130), (560, 300, 150), (740, 230, 120)],
            [(100, 470, 120), (270, 400, 130), (470, 330, 120), (660, 260, 140)],
            [(70, 450, 130), (250, 360, 130), (450, 290, 130), (650, 220, 150)],
            [(120, 470, 120), (300, 390, 120), (480, 310, 120), (680, 230, 130)],
            [(70, 460, 120), (240, 380, 120), (420, 300, 120), (610, 220, 120), (770, 330, 100)],
            [(100, 450, 110), (270, 370, 110), (440, 290, 110), (610, 210, 110), (780, 350, 100)],
            [(70, 470, 110), (240, 390, 110), (410, 310, 110), (580, 230, 110), (760, 330, 110)],
            [(100, 440, 120), (280, 350, 110), (460, 270, 110), (640, 190, 120)],
            [(60, 470, 110), (230, 390, 110), (400, 310, 110), (570, 230, 110), (750, 350, 110)],
            [(100, 460, 100), (250, 380, 100), (400, 300, 100), (550, 220, 100), (700, 300, 100)],
            [(60, 450, 100), (220, 370, 100), (380, 290, 100), (540, 210, 100), (700, 300, 100)],
            [(100, 470, 100), (260, 390, 100), (420, 310, 100), (580, 230, 100), (740, 350, 100)],
            [(60, 450, 100), (220, 370, 100), (380, 290, 100), (540, 210, 100), (700, 300, 100)]
        ]

        layout = layouts[self.number - 1]

        for x, y, width in layout:
            self.platforms.add(Platform(x, y, width))

        coin_positions = []

        for x, y, width in layout:
            coin_positions.append((x + width // 2, y - 25))

        coin_positions.extend([(820, 510), (450, 510)])

        for x, y in coin_positions:
            self.coins.add(Collectible(x, y))

        ground_enemy_positions = [
            (320, 521, 250, 470),
            (600, 521, 500, 760),
            (760, 521, 700, 870),
            (450, 521, 350, 650)
        ]

        platform_enemy_positions = []

        for x, y, width in layout:
            platform_enemy_positions.append(
                (x + 10, y - 34, x, x + width)
            )

        all_enemy_positions = ground_enemy_positions + platform_enemy_positions

        for i in range(min(enemy_count, len(all_enemy_positions))):
            x, y, left, right = all_enemy_positions[i]

            self.enemies.add(
                Enemy(
                    x,
                    y,
                    left,
                    right,
                    enemy_speed,
                    fire_delay
                )
            )

