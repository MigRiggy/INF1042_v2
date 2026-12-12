import pygame

class Collectible(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((26, 30), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (170, 105, 20), (3, 2, 20, 26))
        pygame.draw.ellipse(self.image, (255, 204, 48), (5, 2, 16, 24))
        pygame.draw.ellipse(self.image, (255, 235, 128), (8, 5, 5, 16))
        pygame.draw.circle(self.image, (195, 125, 22), (13, 14), 4, 1)
        self.rect = self.image.get_rect(center=(x, y))
