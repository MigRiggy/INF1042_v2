"""projectile.py — Classe Bullet : tirs du joueur (lasers) et des ennemis (orbes)."""
import math

import pygame
from pygame.math import Vector2

from settings import WIDTH, HEIGHT

_cache = {}


def _laser_image():
    """Capsule lumineuse cyan avec un cœur blanc (dessinée avec des rectangles arrondis concentriques)."""
    s = pygame.Surface((14, 36), pygame.SRCALPHA)
    layers = [(14, 36, (60, 200, 255, 50)), (10, 32, (80, 220, 255, 120)),
              (6, 28, (150, 240, 255, 230)), (3, 24, (255, 255, 255, 255))]
    for w, h, col in layers:
        r = pygame.Rect(0, 0, w, h)
        r.center = (7, 18)
        pygame.draw.rect(s, col, r, border_radius=w // 2)
    return s


def _orb_image(radius, outer, inner):
    size = radius * 2 + 2
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    c = size // 2
    for r in range(radius, 0, -1):
        t = 1 - r / radius
        col = tuple(int(outer[i] + (inner[i] - outer[i]) * t ** 1.4) for i in range(3))
        pygame.draw.circle(s, (*col, int(70 + 185 * t ** 0.6)), (c, c), r)
    return s


def _get_image(kind, angle):
    key = (kind, round(angle / 3) * 3)
    if key not in _cache:
        if kind == "laser":
            _cache[key] = pygame.transform.rotate(_laser_image(), key[1])
        elif kind == "orb":
            _cache[key] = _orb_image(10, (255, 40, 60), (255, 235, 210))
        else:  # "bigorb"
            _cache[key] = _orb_image(15, (255, 60, 200), (255, 240, 255))
    return _cache[key]


class Bullet(pygame.sprite.Sprite):
    """Projectile générique.

    velocity : vecteur vitesse (pixels / s)
    friendly : True = tir du joueur, False = tir ennemi
    kind     : "laser" | "orb" | "bigorb" (apparence)
    """

    RADII = {"laser": 6, "orb": 8, "bigorb": 12}

    def __init__(self, pos, velocity, damage=1, friendly=True, kind=None):
        super().__init__()
        self.kind = kind or ("laser" if friendly else "orb")
        self.friendly = friendly
        self.damage = damage
        self.pos = Vector2(pos)
        self.vel = Vector2(velocity)
        angle = math.degrees(math.atan2(-self.vel.x, -self.vel.y))
        self.image = _get_image(self.kind, angle)
        self.rect = self.image.get_rect(center=self.pos)
        self.radius = self.RADII[self.kind]

    def update(self, dt):
        self.pos += self.vel * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        if not (-50 < self.pos.x < WIDTH + 50 and -60 < self.pos.y < HEIGHT + 60):
            self.kill()
