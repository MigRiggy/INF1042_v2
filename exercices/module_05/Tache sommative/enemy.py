"""enemy.py — Ennemis : Drone, Chaser (kamikaze), Shooter, Tank et Boss.

Héritage : chaque ennemi spécialise la classe de base `Enemy` en redéfinissant
`update()` (comportement) et en fournissant sa propre image.
"""
import math
import random

import pygame
from pygame.math import Vector2

from settings import *
from projectile import Bullet
from utils import blit_glow, lerp_color


# --------------------------------------------------------------------------- #
# Dessin procédural des vaisseaux (tous orientés vers le BAS)
# --------------------------------------------------------------------------- #
def _poly(surf, fill, pts, outline=None, width=2):
    pygame.draw.polygon(surf, fill, pts)
    if outline:
        pygame.draw.polygon(surf, outline, pts, width)


def _drone_image():
    s = pygame.Surface((46, 46), pygame.SRCALPHA)
    _poly(s, (150, 30, 70), [(23, 44), (44, 12), (34, 7), (23, 15), (12, 7), (2, 12)], (255, 110, 150))
    _poly(s, (225, 60, 100), [(23, 38), (36, 14), (23, 20), (10, 14)])
    pygame.draw.circle(s, (255, 225, 110), (23, 22), 6)
    pygame.draw.circle(s, WHITE, (23, 22), 3)
    return s


def _chaser_image():
    s = pygame.Surface((40, 52), pygame.SRCALPHA)
    _poly(s, (110, 50, 190), [(20, 50), (38, 8), (20, 16), (2, 8)], (205, 150, 255))
    _poly(s, (255, 140, 40), [(20, 38), (28, 14), (20, 19), (12, 14)])
    pygame.draw.circle(s, (255, 240, 180), (20, 18), 3)
    return s


def _shooter_image():
    s = pygame.Surface((64, 56), pygame.SRCALPHA)
    pygame.draw.rect(s, (30, 70, 70), (8, 28, 8, 24), border_radius=3)
    pygame.draw.rect(s, (30, 70, 70), (48, 28, 8, 24), border_radius=3)
    _poly(s, (20, 120, 110), [(32, 52), (60, 24), (50, 6), (14, 6), (4, 24)], (90, 255, 220))
    _poly(s, (10, 70, 70), [(32, 44), (48, 22), (42, 12), (22, 12), (16, 22)])
    pygame.draw.circle(s, (255, 90, 90), (32, 26), 8)
    pygame.draw.circle(s, WHITE, (32, 26), 3)
    return s


def _tank_image():
    s = pygame.Surface((92, 92), pygame.SRCALPHA)
    c = Vector2(46, 46)
    pts = [(c.x + 40 * math.cos(math.radians(a + 22.5)), c.y + 40 * math.sin(math.radians(a + 22.5)))
           for a in range(0, 360, 45)]
    _poly(s, (120, 70, 25), pts, (255, 190, 90), 3)
    inner = [(c.x + 28 * math.cos(math.radians(a + 22.5)), c.y + 28 * math.sin(math.radians(a + 22.5)))
             for a in range(0, 360, 45)]
    _poly(s, (170, 100, 35), inner, (255, 220, 140))
    for ang in (60, 90, 120):
        r = math.radians(ang)
        pygame.draw.line(s, (60, 35, 10), c, (c.x + 40 * math.cos(r), c.y + 40 * math.sin(r)), 8)
    pygame.draw.circle(s, (255, 70, 50), c, 11)
    pygame.draw.circle(s, (255, 230, 200), c, 5)
    return s


def _boss_image(enraged=False):
    w, h = 250, 160
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    cx = w // 2
    hull = (70, 24, 70) if not enraged else (110, 18, 30)
    edge = (230, 110, 255) if not enraged else (255, 120, 90)
    # ailes
    _poly(s, hull, [(cx, 150), (w - 4, 40), (w - 36, 22), (cx, 60), (36, 22), (4, 40)], edge, 3)
    # canons latéraux
    for x in (26, w - 26):
        pygame.draw.rect(s, (40, 14, 44), (x - 9, 40, 18, 62), border_radius=5)
        pygame.draw.rect(s, edge, (x - 9, 40, 18, 62), 2, border_radius=5)
        pygame.draw.circle(s, (255, 90, 90), (x, 104), 6)
    # coque centrale
    _poly(s, (90, 34, 96) if not enraged else (140, 26, 40),
          [(cx, 156), (cx + 48, 70), (cx + 30, 12), (cx - 30, 12), (cx - 48, 70)], edge, 3)
    for i in range(3):
        pygame.draw.line(s, edge, (cx - 30 + i * 30, 22), (cx - 18 + i * 18, 110), 2)
    # noyau
    pygame.draw.circle(s, (30, 10, 40), (cx, 66), 24)
    pygame.draw.circle(s, (255, 70, 120) if not enraged else (255, 200, 60), (cx, 66), 18)
    pygame.draw.circle(s, WHITE, (cx, 66), 8)
    return s


_images = {}


def _img(name, factory):
    if name not in _images:
        _images[name] = factory()
    return _images[name]


def _flash(img):
    f = img.copy()
    f.fill((95, 95, 95, 0), special_flags=pygame.BLEND_RGB_ADD)
    return f


def _dir(angle_deg, speed):
    """Vecteur vitesse : 0° = vers le bas, positif = vers la droite."""
    a = math.radians(angle_deg)
    return Vector2(math.sin(a), math.cos(a)) * speed


def _angle_to(src, dst):
    d = Vector2(dst) - Vector2(src)
    return math.degrees(math.atan2(d.x, d.y)) if d.length_squared() else 0.0


# --------------------------------------------------------------------------- #
# Classe de base
# --------------------------------------------------------------------------- #
class Enemy(pygame.sprite.Sprite):
    kind = "enemy"

    def __init__(self, pos, hp, radius, base_image):
        super().__init__()
        self.pos = Vector2(pos)
        self.hp = self.max_hp = hp
        self.radius = radius
        self.base_image = base_image
        self.image = base_image
        self.rect = self.image.get_rect(center=self.pos)
        self.hit_timer = 0.0
        self.invulnerable = False
        self.t = random.uniform(0, 10)

    # collision cercle-cercle avec un objet qui possède .pos et .radius
    def collides(self, other):
        return (self.pos - other.pos).length_squared() < (self.radius + other.radius) ** 2

    def take_damage(self, amount):
        """Renvoie True si l'ennemi est détruit."""
        if self.invulnerable:
            return False
        self.hp -= amount
        self.hit_timer = 0.08
        return self.hp <= 0

    def current_image(self):
        return self.base_image

    def update(self, dt, target, now):
        """Renvoie la liste des projectiles tirés pendant cette image."""
        self.t += dt
        self.hit_timer = max(0.0, self.hit_timer - dt)
        bullets = self.behave(dt, target)
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        if self.pos.y > HEIGHT + 90 or self.pos.x < -120 or self.pos.x > WIDTH + 120:
            self.kill()
        return bullets

    def behave(self, dt, target):
        return []

    def draw(self, surf):
        img = self.current_image()
        if self.hit_timer > 0:
            img = _flash(img)
        surf.blit(img, img.get_rect(center=(round(self.pos.x), round(self.pos.y))))


# --------------------------------------------------------------------------- #
# Ennemis
# --------------------------------------------------------------------------- #
class Drone(Enemy):
    """Descend en ondulant. Ne tire pas, mais arrive en formations."""
    kind = "drone"

    def __init__(self, x, y, diff, amp=None, phase=0.0, freq=None):
        super().__init__((x, y), 1, 20, _img("drone", _drone_image))
        self.base_x = x
        self.speed = random.uniform(110, 150) * diff["speed"]
        self.amp = random.uniform(30, 100) if amp is None else amp
        self.freq = random.uniform(1.4, 2.4) if freq is None else freq
        self.phase = phase
        self.score_value = SCORE["drone"]

    def behave(self, dt, target):
        self.pos.y += self.speed * dt
        self.pos.x = self.base_x + math.sin(self.t * self.freq + self.phase) * self.amp
        return []


class Chaser(Enemy):
    """Kamikaze : fonce vers le joueur, puis continue tout droit s'il le dépasse."""
    kind = "chaser"
    _rot_cache = {}

    def __init__(self, x, y, diff):
        super().__init__((x, y), 2, 18, _img("chaser", _chaser_image))
        self.speed = 215 * diff["speed"]
        self.vel = Vector2(0, self.speed * 0.6)
        self.homing = True
        self.score_value = SCORE["chaser"]

    def behave(self, dt, target):
        if self.homing:
            desired = Vector2(target) - self.pos
            if desired.length_squared() > 0:
                desired.scale_to_length(self.speed)
                self.vel = self.vel.lerp(desired, min(1.0, 1.7 * dt))
            if self.pos.y > target[1] + 30:
                self.homing = False
        self.pos += self.vel * dt
        return []

    def current_image(self):
        angle = round(math.degrees(math.atan2(self.vel.x, self.vel.y)) / 10) * 10
        if angle not in Chaser._rot_cache:
            Chaser._rot_cache[angle] = pygame.transform.rotate(self.base_image, angle)
        return Chaser._rot_cache[angle]


class Shooter(Enemy):
    """Se place en haut de l'écran, se déplace latéralement et tire sur le joueur."""
    kind = "shooter"

    def __init__(self, x, y, diff):
        super().__init__((x, y), 3, 26, _img("shooter", _shooter_image))
        self.diff = diff
        self.stop_y = random.uniform(100, 230)
        self.dir = random.choice((-1, 1))
        self.speed = 95 * diff["speed"]
        self.cool = random.uniform(0.8, 1.6)
        self.score_value = SCORE["shooter"]

    def behave(self, dt, target):
        bullets = []
        if self.pos.y < self.stop_y:
            self.pos.y += 130 * dt
        else:
            self.pos.x += self.dir * self.speed * dt
            if self.pos.x < 60 or self.pos.x > WIDTH - 60:
                self.dir *= -1
            self.pos.y += math.sin(self.t * 2) * 12 * dt
        self.cool -= dt
        if self.cool <= 0 and self.pos.y > 30:
            ang = _angle_to(self.pos, target)
            bullets.append(Bullet(self.pos + (0, 24), _dir(ang, ENEMY_BULLET_SPEED * self.diff["speed"]),
                                  friendly=False))
            self.cool = random.uniform(1.4, 2.2) / self.diff["fire"]
        return bullets


class Tank(Enemy):
    """Blindé lent : beaucoup de points de vie, tire en éventail."""
    kind = "tank"

    def __init__(self, x, y, diff):
        super().__init__((x, y), 16, 40, _img("tank", _tank_image))
        self.diff = diff
        self.dir = random.choice((-1, 1))
        self.stop_y = random.uniform(110, 180)
        self.cool = 1.5
        self.score_value = SCORE["tank"]

    def behave(self, dt, target):
        bullets = []
        if self.pos.y < self.stop_y:
            self.pos.y += 60 * dt
        else:
            self.pos.x += self.dir * 38 * dt
            if self.pos.x < 100 or self.pos.x > WIDTH - 100:
                self.dir *= -1
        self.cool -= dt
        if self.cool <= 0 and self.pos.y > 30:
            base = _angle_to(self.pos, target)
            for off in (-20, 0, 20):
                bullets.append(Bullet(self.pos + (0, 30), _dir(base + off, ENEMY_BULLET_SPEED * 0.95),
                                      friendly=False))
            self.cool = 2.4 / self.diff["fire"]
        return bullets

    def draw(self, surf):
        super().draw(surf)
        if self.hp < self.max_hp:   # petite barre de vie
            w = 60
            x, y = int(self.pos.x - w / 2), int(self.pos.y + 50)
            pygame.draw.rect(surf, (30, 20, 20), (x, y, w, 6))
            pygame.draw.rect(surf, ORANGE, (x, y, int(w * self.hp / self.max_hp), 6))


class Boss(Enemy):
    """Vaisseau amiral : 3 phases d'attaque selon ses points de vie restants."""
    kind = "boss"

    def __init__(self, diff):
        super().__init__((WIDTH / 2, -170), BOSS_HP, 70, _img("boss1", _boss_image))
        self.diff = diff
        self.entering = True
        self.invulnerable = True
        self.phase = 1
        self.phase_changed = False
        self.stun = 0.0
        self.timers = {"fan": 1.5, "radial": 3.0, "spiral": 0.0}
        self.spiral_angle = 0.0
        self.score_value = SCORE["boss"]
        self.hitbox = pygame.Rect(0, 0, 170, 100)

    def collides(self, other):
        self.hitbox.center = (round(self.pos.x), round(self.pos.y + 8))
        return self.hitbox.collidepoint(other.pos) or self.hitbox.inflate(
            other.radius * 2, other.radius * 2).collidepoint(other.pos)

    def current_image(self):
        return _img("boss3", lambda: _boss_image(True)) if self.phase == 3 else self.base_image

    def consume_phase_change(self):
        changed, self.phase_changed = self.phase_changed, False
        return changed

    def behave(self, dt, target):
        bullets = []
        if self.entering:
            self.pos.y += 90 * dt
            if self.pos.y >= 215:
                self.pos.y = 215
                self.entering = False
                self.invulnerable = False
        else:
            speed = 1 + 0.35 * (self.phase - 1)
            self.pos.x = WIDTH / 2 + math.sin(self.t * 0.7 * speed) * (WIDTH / 2 - 170)
            self.pos.y = 215 + math.sin(self.t * 1.3) * 16
            ratio = self.hp / self.max_hp
            new_phase = 1 if ratio > 0.66 else 2 if ratio > 0.33 else 3
            if new_phase != self.phase:
                self.phase = new_phase
                self.phase_changed = True
                self.stun = 1.2
                self.timers = {"fan": 2.0, "radial": 2.5, "spiral": 1.2}
            if self.stun > 0:
                self.stun -= dt
            else:
                bullets = self._attack(dt, target)
        return bullets

    def _attack(self, dt, target):
        bullets = []
        p = self.phase
        for k in self.timers:
            self.timers[k] -= dt
        origin = self.pos + (0, 50)
        sp = ENEMY_BULLET_SPEED

        if self.timers["fan"] <= 0:                       # salve visée
            n = 3 if p == 1 else 5
            base = _angle_to(origin, target)
            for i in range(n):
                off = (i - (n - 1) / 2) * 13
                bullets.append(Bullet(origin, _dir(base + off, sp * 1.05), friendly=False, kind="bigorb"))
            self.timers["fan"] = (1.9, 1.5, 1.25)[p - 1]

        if self.timers["radial"] <= 0:                    # explosion radiale
            n = (14, 16, 20)[p - 1]
            start = random.uniform(0, 360)
            for i in range(n):
                bullets.append(Bullet(origin, _dir(start + i * 360 / n, sp * 0.7), friendly=False))
            self.timers["radial"] = (4.2, 3.5, 2.9)[p - 1]

        if p >= 2 and self.timers["spiral"] <= 0:         # spirale continue
            arms = 1 if p == 2 else 2
            for a in range(arms):
                bullets.append(Bullet(origin, _dir(self.spiral_angle + a * 180, sp * 0.85), friendly=False))
            self.spiral_angle += 17
            self.timers["spiral"] = 0.14 if p == 2 else 0.12

        return bullets

    def draw(self, surf):
        pulse = 0.6 + 0.4 * math.sin(self.t * 5)
        col = (255, 60, 110) if self.phase < 3 else (255, 170, 40)
        blit_glow(surf, (self.pos.x, self.pos.y + 6), 70, col, 0.5 * pulse)
        super().draw(surf)
