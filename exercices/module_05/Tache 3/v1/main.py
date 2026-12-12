import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WHITE
from player import Player
from projectile import Projectile


def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )
    pygame.display.set_caption("Mon jeu 2D")

    clock = pygame.time.Clock()

    player = Player()
    projectiles = pygame.sprite.Group()

    running = True

    while running:
        dt = clock.tick(FPS) / 1000

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_SPACE:
                    player.jump()

                if event.key == pygame.K_f:
                    projectile = Projectile(
                        player.rect.centerx,
                        player.rect.centery,
                        player.facing
                    )

                    projectiles.add(projectile)

        player.handle_movement()
        player.update(dt)

        projectiles.update(dt)

        screen.fill(WHITE)

        player.draw(screen)
        projectiles.draw(screen)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()