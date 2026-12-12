import pygame
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    WHITE, BLACK, RED, GREEN,
    OBSTACLE_WIDTH, OBSTACLE_HEIGHT
)
from player import Player


def main():
    pygame.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Mon jeu 2D - Version 2")

    clock = pygame.time.Clock()
    player = Player()

    obstacles = [
        pygame.Rect(250, 150, OBSTACLE_WIDTH, OBSTACLE_HEIGHT),
        pygame.Rect(520, 350, OBSTACLE_WIDTH, OBSTACLE_HEIGHT),
        pygame.Rect(100, 430, 100, 60)
    ]

    running = True
    collision = False

    while running:
        dt = clock.tick(FPS) / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        old_x = player.x
        old_y = player.y
        player.handle_movement(dt)

        collision = False
        for obstacle in obstacles:
            if player.rect.colliderect(obstacle):
                collision = True
                player.x = old_x
                player.y = old_y
                player.rect.x = round(old_x)
                player.rect.y = round(old_y)
                break

        screen.fill(WHITE)

        for obstacle in obstacles:
            pygame.draw.rect(screen, RED, obstacle)

        player.draw(screen)

        if collision:
            message = "Collision !"
            font = pygame.font.Font(None, 36)
            text = font.render(message, True, RED)
            screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 20))

        font = pygame.font.Font(None, 26)
        instructions = font.render("Déplace-toi avec WASD ou les flèches", True, BLACK)
        screen.blit(instructions, (15, SCREEN_HEIGHT - 30))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
