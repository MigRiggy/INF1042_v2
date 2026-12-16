"""powerup.py — Bonus récupérables laissés par les ennemis."""
import math
import random

import pygame
from pygame.math import Vector2

from settings import *
from utils import blit_glow, get_font

POWERUP_INFO = {
    "weapon": {"color": (255, 210, 60), "label": "A", "name": "Arme", "desc": "Améliore le tir (4 niveaux max)"},
    "shield": {"color": (80, 220, 255), "label": "S", "name": "Bouclier", "desc": "Absorbe le prochain coup"},
    "life": {"color": (255, 90, 110), "label": "+", "name": "Vie", "desc": "Gagne une vie supplémentaire"},
    "bomb": {"color": (255, 150, 50), "label": "B", "name": "Bombe", "desc": "Une bombe de plus (touche B)"},
    "points": {"color": (120, 255, 160), "label": "P", "name": "Points", "desc": f"+{POWERUP_POINTS} points"},
}

_cache = {}


def powerup_image(kind):
    if kind not in _cache:
        info = POWERUP_INFO[kind]
        s = pygame.Surface((38, 38), pygame.SRCALPHA)
        pygame.draw.circle(s, (10, 14, 34, 235), (19, 19), 18)
        pygame.draw.circle(s, info["color"], (19, 19), 18, 3)
        txt = get_font(30).render(info["label"], True, info["color"])
        s.blit(txt, txt.get_rect(center=(19, 20)))
        _cache[kind] = s
    return _cache[kind]


def random_kind():
    kinds, weights = zip(*DROP_WEIGHTS.items())
    return random.choices(kinds, weights)[0]


class PowerUp(pygame.sprite.Sprite):
    def __init__(self, pos, kind):
        super().__init__()
        self.kind = kind
        self.color = POWERUP_INFO[kind]["color"]
        self.image = powerup_image(kind)
        self.pos = Vector2(pos)
        self.base_x = self.pos.x
        self.rect = self.image.get_rect(center=self.pos)
        self.radius = 20
        self.t = random.uniform(0, 6)

    def update(self, dt):
        self.t += dt
        self.pos.y += 95 * dt
        self.pos.x = self.base_x + math.sin(self.t * 2.5) * 22
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        if self.pos.y > HEIGHT + 40:
            self.kill()

    def draw(self, surf):
        blit_glow(surf, self.pos, 34, self.color, 0.55 + 0.25 * math.sin(self.t * 6))
        surf.blit(self.image, self.rect)
