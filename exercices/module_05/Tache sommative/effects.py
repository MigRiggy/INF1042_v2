"""effects.py — Effets visuels : fond étoilé, nébuleuse, particules, secousses d'écran."""
import math
import random

import pygame
from pygame.math import Vector2

from settings import WIDTH, HEIGHT
from utils import blit_glow, get_font, lerp_color


# --------------------------------------------------------------------------- #
# Fond
# --------------------------------------------------------------------------- #
def make_background(colors, seed=0):
    """Fond dégradé + nuages de nébuleuse (généré une seule fois par niveau)."""
    top, bottom, accent = colors
    rnd = random.Random(seed)
    surf = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        pygame.draw.line(surf, lerp_color(top, bottom, y / HEIGHT), (0, y), (WIDTH, y))
    for _ in range(11):
        r = rnd.randint(120, 260)
        c = tuple(int(ch * rnd.uniform(0.18, 0.4)) for ch in accent)
        blit_glow(surf, (rnd.randint(0, WIDTH), rnd.randint(0, HEIGHT)), r, c, 0.9)
    return surf


class Starfield:
    """Étoiles en parallaxe sur 3 couches pour donner une impression de profondeur."""

    def __init__(self, count=120):
        self.stars = []
        for _ in range(count):
            layer = random.choice((0, 0, 1, 1, 2))
            self.stars.append([random.uniform(0, WIDTH), random.uniform(0, HEIGHT), layer])
        self.speeds = (35, 85, 170)
        self.sizes = (1, 2, 2)
        self.colors = ((120, 130, 170), (180, 195, 235), (255, 255, 255))

    def update(self, dt, boost=1.0):
        for s in self.stars:
            s[1] += self.speeds[s[2]] * boost * dt
            if s[1] > HEIGHT:
                s[0], s[1] = random.uniform(0, WIDTH), -4

    def draw(self, surf):
        for x, y, layer in self.stars:
            size = self.sizes[layer]
            if layer == 2:   # traînée sur la couche rapide
                pygame.draw.line(surf, self.colors[2], (x, y), (x, y + 6), 2)
            else:
                surf.fill(self.colors[layer], (x, y, size, size))


# --------------------------------------------------------------------------- #
# Particules
# --------------------------------------------------------------------------- #
class Particle:
    __slots__ = ("pos", "vel", "color", "life", "max_life", "size", "drag")

    def __init__(self, pos, vel, color, life, size, drag=1.5):
        self.pos = Vector2(pos)
        self.vel = Vector2(vel)
        self.color = color
        self.life = self.max_life = life
        self.size = size
        self.drag = drag

    def update(self, dt):
        self.life -= dt
        self.pos += self.vel * dt
        self.vel *= max(0.0, 1 - self.drag * dt)

    def draw(self, surf):
        t = max(0.0, self.life / self.max_life)
        radius = max(1, int(self.size * (0.35 + 0.65 * t)))
        color = tuple(int(c * t) for c in self.color)
        pygame.draw.circle(surf, color, (int(self.pos.x), int(self.pos.y)), radius)


class Ring:
    """Onde de choc circulaire."""

    def __init__(self, pos, max_radius, color, life=0.45, width=4):
        self.pos = Vector2(pos)
        self.max_radius = max_radius
        self.color = color
        self.life = self.max_life = life
        self.width = width

    def update(self, dt):
        self.life -= dt

    def draw(self, surf):
        t = 1 - max(0.0, self.life / self.max_life)
        radius = int(self.max_radius * (1 - (1 - t) ** 2))
        fade = 1 - t
        color = tuple(int(c * fade) for c in self.color)
        width = max(1, int(self.width * fade))
        if radius > 1:
            pygame.draw.circle(surf, color, (int(self.pos.x), int(self.pos.y)), radius, width)


class Flash:
    """Éclair lumineux bref (halo additif)."""

    def __init__(self, pos, radius, color, life=0.25):
        self.pos = Vector2(pos)
        self.radius = radius
        self.color = color
        self.life = self.max_life = life

    def update(self, dt):
        self.life -= dt

    def draw(self, surf):
        t = max(0.0, self.life / self.max_life)
        blit_glow(surf, self.pos, int(self.radius * (0.6 + 0.4 * t)), self.color, t)


class ParticleSystem:
    def __init__(self):
        self.particles, self.rings, self.flashes = [], [], []

    def clear(self):
        self.particles.clear(); self.rings.clear(); self.flashes.clear()

    def explosion(self, pos, color=(255, 170, 60), count=26, speed=260, size=5, ring=True):
        for _ in range(count):
            a = random.uniform(0, math.tau)
            v = random.uniform(0.15, 1.0) * speed
            c = random.choice((color, (255, 240, 200), lerp_color(color, (255, 80, 40), 0.5)))
            self.particles.append(Particle(pos, (math.cos(a) * v, math.sin(a) * v), c,
                                           random.uniform(0.35, 0.8), random.uniform(size * 0.5, size)))
        self.flashes.append(Flash(pos, int(size * 11), color))
        if ring:
            self.rings.append(Ring(pos, int(size * 9), (255, 220, 160)))

    def sparks(self, pos, color=(255, 255, 200), count=5):
        for _ in range(count):
            a = random.uniform(0, math.tau)
            v = random.uniform(80, 240)
            self.particles.append(Particle(pos, (math.cos(a) * v, math.sin(a) * v), color,
                                           random.uniform(0.12, 0.28), 2.5, 3))

    def trail(self, pos, color, vel=(0, 120)):
        self.particles.append(Particle(pos + Vector2(random.uniform(-3, 3), 0),
                                       (vel[0] + random.uniform(-20, 20), vel[1]),
                                       color, random.uniform(0.18, 0.3), 3.2, 2))

    def shockwave(self, pos, radius, color, life=0.5, width=5):
        self.rings.append(Ring(pos, radius, color, life, width))

    def update(self, dt):
        for group in (self.particles, self.rings, self.flashes):
            for p in group:
                p.update(dt)
            group[:] = [p for p in group if p.life > 0]

    def draw(self, surf):
        for f in self.flashes:
            f.draw(surf)
        for r in self.rings:
            r.draw(surf)
        for p in self.particles:
            p.draw(surf)


# --------------------------------------------------------------------------- #
# Texte flottant & secousse
# --------------------------------------------------------------------------- #
class FloatingText:
    def __init__(self, text, pos, color=(255, 255, 255), size=30, life=0.9):
        self.pos = Vector2(pos)
        self.life = self.max_life = life
        font = get_font(size)
        self.img = font.render(text, True, color)
        self.shadow = font.render(text, True, (0, 0, 0))

    def update(self, dt):
        self.life -= dt
        self.pos.y -= 55 * dt

    def draw(self, surf):
        a = int(255 * min(1.0, self.life / (self.max_life * 0.5)))
        self.img.set_alpha(a)
        self.shadow.set_alpha(a)
        r = self.img.get_rect(center=self.pos)
        surf.blit(self.shadow, r.move(2, 2))
        surf.blit(self.img, r)


class ScreenShake:
    def __init__(self):
        self.trauma = 0.0

    def add(self, amount):
        self.trauma = min(1.0, self.trauma + amount)

    def update(self, dt):
        self.trauma = max(0.0, self.trauma - dt * 1.6)

    @property
    def offset(self):
        if self.trauma <= 0:
            return (0, 0)
        m = 22 * self.trauma ** 2
        return (random.uniform(-m, m), random.uniform(-m, m))
