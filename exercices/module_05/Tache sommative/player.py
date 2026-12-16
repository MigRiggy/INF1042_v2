"""player.py — Classe Player : vaisseau contrôlable, armes, bouclier, bombes, vies."""
import math
import random

import pygame
from pygame.math import Vector2

from settings import *
from projectile import Bullet
from utils import blit_glow


def make_player_image():
    w, h = 56, 64
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    cx = w // 2
    wings = [(cx, 12), (w - 2, h - 14), (w - 12, h - 6), (cx, h - 20), (12, h - 6), (2, h - 14)]
    pygame.draw.polygon(s, (38, 84, 170), wings)
    pygame.draw.polygon(s, (110, 180, 255), wings, 2)
    # saumons d'aile lumineux
    pygame.draw.polygon(s, (255, 90, 110), [(4, h - 16), (10, h - 20), (12, h - 8)])
    pygame.draw.polygon(s, (255, 90, 110), [(w - 4, h - 16), (w - 10, h - 20), (w - 12, h - 8)])
    body = [(cx, 2), (cx + 10, h - 22), (cx + 7, h - 8), (cx - 7, h - 8), (cx - 10, h - 22)]
    pygame.draw.polygon(s, (205, 228, 255), body)
    pygame.draw.polygon(s, (255, 255, 255), body, 2)
    pygame.draw.polygon(s, (70, 190, 255), [(cx, 16), (cx + 4, h - 26), (cx - 4, h - 26)])
    pygame.draw.ellipse(s, (255, 190, 70), (cx - 5, 24, 10, 16))
    pygame.draw.ellipse(s, (255, 250, 210), (cx - 2, 26, 4, 8))
    return s


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        base = make_player_image()
        self.frames = [base,
                       pygame.transform.smoothscale(base, (50, 64)),
                       pygame.transform.smoothscale(base, (44, 64))]  # effet de virage
        self.image = base
        self.pos = Vector2(WIDTH / 2, HEIGHT - 110)
        self.rect = self.image.get_rect(center=self.pos)
        self.vel = Vector2()
        self.radius = PLAYER_HIT_RADIUS
        self.reset_stats()

    def reset_stats(self):
        self.lives = PLAYER_START_LIVES
        self.bombs = PLAYER_START_BOMBS
        self.weapon = 1
        self.shield = False
        self.invincible = 0.0
        self.last_shot = -1.0
        self.bomb_cooldown = 0.0
        self.dead = False
        self.thrust = 0.0

    def respawn_position(self):
        self.pos = Vector2(WIDTH / 2, HEIGHT - 110)
        self.vel = Vector2()

    # -- mise à jour --------------------------------------------------------
    def update(self, dt, keys):
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        target = Vector2(dx, dy)
        if target.length_squared() > 0:
            target.scale_to_length(PLAYER_SPEED)
        self.vel = self.vel.lerp(target, min(1.0, PLAYER_ACCEL * dt))
        self.pos += self.vel * dt
        self.pos.x = max(32, min(WIDTH - 32, self.pos.x))
        self.pos.y = max(130, min(HEIGHT - 44, self.pos.y))
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        self.thrust = max(0.0, min(1.0, -self.vel.y / PLAYER_SPEED))

        tilt = abs(self.vel.x) / PLAYER_SPEED
        self.image = self.frames[0 if tilt < 0.35 else 1 if tilt < 0.75 else 2]

        self.invincible = max(0.0, self.invincible - dt)
        self.bomb_cooldown = max(0.0, self.bomb_cooldown - dt)

    # -- actions ------------------------------------------------------------
    def try_shoot(self, now):
        """Renvoie la liste des projectiles créés (vide si le canon n'est pas prêt)."""
        if self.dead or now - self.last_shot < PLAYER_FIRE_DELAY:
            return []
        self.last_shot = now
        x, y = self.pos.x, self.pos.y - 26
        patterns = {
            1: [(0, 0, 0)],
            2: [(-10, 0, 0), (10, 0, 0)],
            3: [(0, -4, 0), (-14, 2, -9), (14, 2, 9)],
            4: [(-8, -2, 0), (8, -2, 0), (-18, 4, -11), (18, 4, 11), (0, -8, 0)],
        }
        bullets = []
        for ox, oy, ang in patterns[self.weapon]:
            a = math.radians(ang)
            vel = Vector2(math.sin(a), -math.cos(a)) * BULLET_SPEED
            bullets.append(Bullet((x + ox, y + oy), vel, damage=1, friendly=True))
        return bullets

    def use_bomb(self):
        if self.dead or self.bombs <= 0 or self.bomb_cooldown > 0:
            return False
        self.bombs -= 1
        self.bomb_cooldown = 0.6
        self.invincible = max(self.invincible, 0.8)
        return True

    def hit(self):
        """Subit un coup. Renvoie None (invincible), "shield" ou "life"."""
        if self.dead or self.invincible > 0:
            return None
        if self.shield:
            self.shield = False
            self.invincible = 1.0
            return "shield"
        self.lives -= 1
        self.weapon = max(1, self.weapon - 1)
        self.invincible = PLAYER_INVINCIBLE_TIME
        if self.lives <= 0:
            self.dead = True
        return "life"

    # -- bonus --------------------------------------------------------------
    def upgrade_weapon(self):
        if self.weapon >= PLAYER_MAX_WEAPON:
            return False
        self.weapon += 1
        return True

    def add_shield(self):
        if self.shield:
            return False
        self.shield = True
        return True

    def add_life(self):
        if self.lives >= PLAYER_MAX_LIVES:
            return False
        self.lives += 1
        return True

    def add_bomb(self):
        if self.bombs >= PLAYER_MAX_BOMBS:
            return False
        self.bombs += 1
        return True

    # -- affichage ----------------------------------------------------------
    def draw(self, surf, time):
        if self.dead:
            return
        if self.invincible > 0 and not self.shield and int(self.invincible * 14) % 2 == 0:
            return  # clignotement pendant l'invincibilité
        x, y = int(self.pos.x), int(self.pos.y)
        # flamme du réacteur
        flame = int((24 + 14 * self.thrust) * random.uniform(0.8, 1.25))
        blit_glow(surf, (x, y + 34), 38, (40, 110, 255), 0.9)
        pygame.draw.polygon(surf, (255, 150, 50), [(x - 9, y + 24), (x + 9, y + 24), (x, y + 24 + flame)])
        pygame.draw.polygon(surf, (255, 245, 190), [(x - 4, y + 24), (x + 4, y + 24), (x, y + 24 + flame * 0.6)])
        surf.blit(self.image, self.image.get_rect(center=(x, y)))
        if self.shield:
            pulse = 0.75 + 0.25 * math.sin(time * 8)
            blit_glow(surf, (x, y), 54, (30, 130, 170), pulse)
            pygame.draw.circle(surf, (120, 235, 255), (x, y), 42, 2)
            if self.invincible > 0 and int(self.invincible * 14) % 2 == 0:
                pygame.draw.circle(surf, (255, 255, 255), (x, y), 44, 2)
