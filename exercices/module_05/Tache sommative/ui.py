"""ui.py — Interface : HUD (score, vies…), menus, bannières, panneaux."""
import math

import pygame

from settings import *
from player import make_player_image
from utils import draw_text, gradient_text, blit_glow, lerp_color


def panel(surf, rect, alpha=150, border=(90, 230, 255), radius=10):
    rect = pygame.Rect(rect)
    s = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(s, (*UI_BG, alpha), s.get_rect(), border_radius=radius)
    pygame.draw.rect(s, (*border, 130), s.get_rect(), 2, border_radius=radius)
    surf.blit(s, rect.topleft)


def draw_bar(surf, rect, ratio, color, back=(20, 26, 52)):
    rect = pygame.Rect(rect)
    pygame.draw.rect(surf, back, rect, border_radius=4)
    inner = rect.copy()
    inner.width = int(rect.width * max(0.0, min(1.0, ratio)))
    if inner.width > 0:
        pygame.draw.rect(surf, color, inner, border_radius=4)
        pygame.draw.rect(surf, lerp_color(color, WHITE, 0.5),
                         (inner.x, inner.y, inner.width, max(2, rect.height // 3)), border_radius=4)
    pygame.draw.rect(surf, (120, 140, 190), rect, 1, border_radius=4)


# --------------------------------------------------------------------------- #
# HUD
# --------------------------------------------------------------------------- #
class HUD:
    def __init__(self):
        self.display_score = 0.0
        self.life_icon = pygame.transform.smoothscale(make_player_image(), (22, 26))

    def update(self, dt, score):
        diff = score - self.display_score
        self.display_score = score if abs(diff) < 1 else self.display_score + diff * min(1.0, dt * 9)

    def reset(self, score=0):
        self.display_score = score

    def draw(self, surf, game, time):
        p = game.player
        # --- score
        panel(surf, (14, 12, 240, 88))
        draw_text(surf, "SCORE", 22, GREY, (28, 22), "topleft", shadow=False)
        draw_text(surf, f"{int(self.display_score):07d}", 46, WHITE, (28, 40), "topleft")
        draw_text(surf, f"RECORD {game.high_score:07d}", 20, YELLOW, (28, 78), "topleft", shadow=False)

        # --- combo
        mult = game.multiplier
        if mult > 1:
            pulse = 1 + 0.06 * math.sin(time * 12)
            draw_text(surf, f"COMBO x{mult}", int(34 * pulse), YELLOW, (22, 124), "midleft")
            draw_bar(surf, (22, 144, 150, 7), game.combo_timer / COMBO_WINDOW, ORANGE)

        # --- niveau + progression
        cfg = game.cfg
        panel(surf, (WIDTH // 2 - 160, 12, 320, 54))
        draw_text(surf, f"NIVEAU {game.level_index + 1}  ·  {cfg['name'].upper()}", 22, CYAN,
                  (WIDTH // 2, 28), shadow=False)
        prog = 1.0 if game.boss else game.level.progress(len(game.enemies))
        if cfg["boss"] and not game.boss:
            prog = min(prog, 0.97)
        draw_bar(surf, (WIDTH // 2 - 140, 46, 280, 10), prog, CYAN)

        # --- vies / bombes / arme
        panel(surf, (WIDTH - 254, 12, 240, 100))
        for i in range(PLAYER_MAX_LIVES):
            icon = self.life_icon.copy()
            if i >= p.lives:
                icon.fill((40, 50, 80, 255), special_flags=pygame.BLEND_RGBA_MULT)
            surf.blit(icon, (WIDTH - 242 + i * 30, 20))
        for i in range(PLAYER_MAX_BOMBS):
            c = (WIDTH - 230 + i * 30, 62)
            if i < p.bombs:
                blit_glow(surf, c, 16, ORANGE, 0.5)
                pygame.draw.circle(surf, ORANGE, c, 9)
                pygame.draw.circle(surf, (255, 240, 180), c, 4)
            else:
                pygame.draw.circle(surf, DARK_GREY, c, 9, 2)
        draw_text(surf, "BOMBE [B]", 16, GREY, (WIDTH - 118, 62), "midleft", shadow=False)
        draw_text(surf, "ARME", 16, GREY, (WIDTH - 242, 92), "midleft", shadow=False)
        for i in range(PLAYER_MAX_WEAPON):
            r = pygame.Rect(WIDTH - 196 + i * 30, 86, 24, 12)
            pygame.draw.rect(surf, YELLOW if i < p.weapon else (35, 42, 70), r, border_radius=3)
        if p.shield:
            draw_text(surf, "S", 24, CYAN, (WIDTH - 40, 92), shadow=False)

        # --- barre du boss
        boss = game.boss
        if boss and boss.alive():
            panel(surf, (WIDTH // 2 - 270, 76, 540, 46), border=(255, 110, 150))
            draw_text(surf, "AMIRAL DE LA FLOTTE", 20, (255, 150, 180), (WIDTH // 2, 90), shadow=False)
            ratio = boss.hp / boss.max_hp
            col = (255, 80, 110) if boss.phase < 3 else (255, 170, 40)
            draw_bar(surf, (WIDTH // 2 - 250, 102, 500, 12), ratio, col)


# --------------------------------------------------------------------------- #
# Bannière (début / fin de niveau)
# --------------------------------------------------------------------------- #
class Banner:
    def __init__(self, title, subtitle="", duration=3.0, color=CYAN, lines=()):
        self.title, self.subtitle, self.lines = title, subtitle, lines
        self.duration = self.timer = duration
        self.color = color

    @property
    def done(self):
        return self.timer <= 0

    def update(self, dt):
        self.timer -= dt

    def draw(self, surf, y=250):
        elapsed = self.duration - self.timer
        alpha = max(0.0, min(1.0, elapsed / 0.4, self.timer / 0.5))
        if alpha <= 0:
            return
        slide = int((1 - min(1.0, elapsed / 0.4)) * 40)
        band = pygame.Surface((WIDTH, 150), pygame.SRCALPHA)
        for i in range(150):
            a = int(150 * alpha * (1 - abs(i - 75) / 75) ** 0.6)
            pygame.draw.line(band, (0, 0, 10, a), (0, i), (WIDTH, i))
        surf.blit(band, (0, y - 75))
        draw_text(surf, self.title, 74, self.color, (WIDTH // 2 + slide, y - 12), alpha=int(255 * alpha))
        if self.subtitle:
            draw_text(surf, self.subtitle, 28, WHITE, (WIDTH // 2 - slide, y + 32), alpha=int(230 * alpha))
        for i, line in enumerate(self.lines):
            draw_text(surf, line, 24, YELLOW, (WIDTH // 2, y + 70 + i * 26), alpha=int(230 * alpha))


# --------------------------------------------------------------------------- #
# Menu
# --------------------------------------------------------------------------- #
class Menu:
    """Menu vertical navigable au clavier (↑ ↓ Entrée) et à la souris."""

    def __init__(self, items, on_move=None, on_select=None, size=46, spacing=62):
        self.items = items            # liste de (libellé, action)
        self.index = 0
        self.rects = []
        self.on_move, self.on_select = on_move, on_select
        self.size, self.spacing = size, spacing

    def reset(self):
        self.index = 0

    def _move(self, new):
        if new != self.index:
            self.index = new
            if self.on_move:
                self.on_move()

    def handle_event(self, event):
        """Renvoie l'action choisie ou None."""
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self._move((self.index - 1) % len(self.items))
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self._move((self.index + 1) % len(self.items))
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return self._choose()
        elif event.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self._move(i)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.index = i
                    return self._choose()
        return None

    def _choose(self):
        if self.on_select:
            self.on_select()
        return self.items[self.index][1]

    def draw(self, surf, cx, top, time):
        self.rects = []
        for i, (label, _) in enumerate(self.items):
            y = top + i * self.spacing
            selected = i == self.index
            rect = pygame.Rect(0, 0, 400, 52)
            rect.center = (cx, y)
            self.rects.append(rect)
            if selected:
                hl = pygame.Surface(rect.size, pygame.SRCALPHA)
                pulse = 0.5 + 0.5 * math.sin(time * 6)
                pygame.draw.rect(hl, (90, 230, 255, int(35 + 25 * pulse)), hl.get_rect(), border_radius=12)
                pygame.draw.rect(hl, (90, 230, 255, 200), hl.get_rect(), 2, border_radius=12)
                surf.blit(hl, rect.topleft)
                draw_text(surf, label, self.size, WHITE, rect.center)
                off = 8 * math.sin(time * 8)
                draw_text(surf, ">", self.size, CYAN, (rect.left + 26 + off, rect.centery))
                draw_text(surf, "<", self.size, CYAN, (rect.right - 26 - off, rect.centery))
            else:
                draw_text(surf, label, self.size - 6, GREY, rect.center)


def draw_title(surf, time, y=160):
    """Grand titre animé avec dégradé et halo pulsant."""
    pulse = 0.55 + 0.25 * math.sin(time * 2)
    blit_glow(surf, (WIDTH // 2, y), 260, (30, 90, 200), pulse)
    title = gradient_text("NÉBULEUSE", 150, (255, 255, 255), (70, 190, 255))
    sh = gradient_text("NÉBULEUSE", 150, (10, 30, 80), (10, 30, 80))
    r = title.get_rect(center=(WIDTH // 2, y + math.sin(time * 1.5) * 4))
    surf.blit(sh, r.move(4, 5))
    surf.blit(title, r)
    draw_text(surf, "D É F E N S E U R   D E   L ' E S P A C E", 28, (170, 200, 255), (WIDTH // 2, y + 70))
