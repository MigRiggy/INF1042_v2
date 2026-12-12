
import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WHITE, BLACK, SKY, GREEN
from player import Player
from projectile import Projectile
from level import Level


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()

        self.font = pygame.font.Font(None, 34)
        self.big_font = pygame.font.Font(None, 72)

        self.state = "menu"
        self.score = 0
        self.level_number = 1
        self.max_levels = 15

        self.projectiles = pygame.sprite.Group()
        self.enemy_projectiles = pygame.sprite.Group()
        self.start_level()

    def start_level(self):
        old_lives = 3

        if hasattr(self, "player"):
            old_lives = self.player.lives

        self.level = Level(self.level_number)
        self.player = Player(40, 490)
        self.player.lives = old_lives

        self.projectiles.empty()
        self.enemy_projectiles.empty()

    def get_difficulty_name(self):
        if self.level_number <= 3:
            return "Easy"

        elif self.level_number <= 7:
            return "Medium"

        elif self.level_number <= 11:
            return "Hard"

        return "Impossible"

    def draw_text(self, text, font, color, x, y, center=False):
        image = font.render(text, True, color)
        rect = image.get_rect()

        if center:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)

        self.screen.blit(image, rect)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:

                if self.state == "menu" and event.key == pygame.K_RETURN:
                    self.state = "playing"


                elif self.state in ("won", "game_over") and event.key == pygame.K_r:
                    self.score = 0
                    self.level_number = 1
                    self.player.lives = 3
                    self.start_level()
                    self.state = "playing"

                elif self.state == "playing":

                    if event.key == pygame.K_UP:
                        self.player.jump()

                    elif event.key == pygame.K_f:
                        direction = 1

                        if pygame.key.get_pressed()[pygame.K_LEFT]:
                            direction = -1

                        shot = Projectile(
                            self.player.rect.centerx,
                            self.player.rect.centery,
                            direction
                        )

                        self.projectiles.add(shot)

        return True

    def update(self):
        self.player.update(self.level.platforms)

        self.level.enemies.update(self.player, self.enemy_projectiles)
        self.projectiles.update()
        self.enemy_projectiles.update()
        bullet_hits = pygame.sprite.spritecollide(
            self.player,
            self.enemy_projectiles,
            True
        )

        if bullet_hits:
            self.player.take_damage()

        if self.player.lives <= 0:
            self.state = "game_over"
        collected = pygame.sprite.spritecollide(
            self.player,
            self.level.coins,
            True
        )

        self.score += len(collected) * 10

        hits = pygame.sprite.groupcollide(
            self.projectiles,
            self.level.enemies,
            True,
            True
        )

        self.score += len(hits) * 20

        enemy_collision = pygame.sprite.spritecollide(
            self.player,
            self.level.enemies,
            False
        )

        if enemy_collision:
            self.player.take_damage()

            if self.player.lives <= 0:
                self.state = "game_over"

        if self.player.rect.top > SCREEN_HEIGHT:
            self.player.lives = 0
            self.state = "game_over"

        if self.player.rect.colliderect(self.level.goal):

            if self.level_number < self.max_levels:
                self.level_number += 1
                self.start_level()

            else:
                self.state = "won"

    def draw_background(self):
        self.screen.fill(SKY)

        pygame.draw.circle(
            self.screen,
            (255, 225, 90),
            (760, 90),
            45
        )

        pygame.draw.polygon(
            self.screen,
            (100, 155, 150),
            [(0, 390), (170, 170), (350, 390)]
        )

        pygame.draw.polygon(
            self.screen,
            (80, 135, 130),
            [(280, 390), (520, 140), (750, 390)]
        )

        for x in range(40, 900, 150):
            pygame.draw.rect(
                self.screen,
                (105, 65, 35),
                (x, 400, 22, 155)
            )

            pygame.draw.circle(
                self.screen,
                (35, 125, 55),
                (x + 10, 385),
                48
            )

    def draw_portal(self):
        pygame.draw.ellipse(
            self.screen,
            (45, 20, 100),
            self.level.goal
        )

        pygame.draw.ellipse(
            self.screen,
            (160, 80, 255),
            self.level.goal.inflate(-10, -10)
        )

        pygame.draw.ellipse(
            self.screen,
            (220, 180, 255),
            self.level.goal.inflate(-22, -20)
        )

    def draw_game(self):
        self.draw_background()

        self.level.platforms.draw(self.screen)
        self.level.coins.draw(self.screen)
        self.level.enemies.draw(self.screen)
        self.projectiles.draw(self.screen)
        self.enemy_projectiles.draw(self.screen)
        self.draw_portal()

        if self.player.invulnerability == 0 or self.player.invulnerability % 10 < 5:
            self.screen.blit(self.player.image, self.player.rect)

        self.draw_text(
            f"Score: {self.score}",
            self.font,
            BLACK,
            15,
            12
        )

        self.draw_text(
            f"Lives: {self.player.lives}",
            self.font,
            BLACK,
            15,
            45
        )

        self.draw_text(
            f"Level: {self.level_number}/{self.max_levels}",
            self.font,
            BLACK,
            740,
            12
        )

        self.draw_text(
            self.get_difficulty_name(),
            self.font,
            BLACK,
            740,
            45
        )

    def draw(self):
        if self.state == "menu":
            self.draw_background()

            self.draw_text(
                "PIXEL ADVENTURE",
                self.big_font,
                WHITE,
                SCREEN_WIDTH // 2,
                190,
                True
            )

            self.draw_text(
                "15 LEVELS - 4 DIFFICULTY GROUPS",
                self.font,
                BLACK,
                SCREEN_WIDTH // 2,
                270,
                True
            )

            self.draw_text(
                "Move: LEFT / RIGHT     Jump: UP     Shoot: F",
                self.font,
                BLACK,
                SCREEN_WIDTH // 2,
                320,
                True
            )

            self.draw_text(
                "Press ENTER to start",
                self.font,
                BLACK,
                SCREEN_WIDTH // 2,
                390,
                True
            )

        elif self.state == "playing":
            self.draw_game()

        else:
            self.draw_background()

            message = "YOU WIN!" if self.state == "won" else "GAME OVER"

            self.draw_text(
                message,
                self.big_font,
                WHITE,
                SCREEN_WIDTH // 2,
                230,
                True
            )

            self.draw_text(
                f"Final score: {self.score}",
                self.font,
                BLACK,
                SCREEN_WIDTH // 2,
                310,
                True
            )

            self.draw_text(
                "Press R to play again",
                self.font,
                BLACK,
                SCREEN_WIDTH // 2,
                370,
                True
            )

        pygame.display.flip()

    def run(self):
        running = True

        while running:
            running = self.handle_events()

            if self.state == "playing":
                self.update()

            self.draw()
            self.clock.tick(FPS)
