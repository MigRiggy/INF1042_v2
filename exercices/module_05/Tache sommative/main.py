"""main.py — NÉBULEUSE : shoot'em up spatial en Pygame.

Lancer le jeu :   python main.py

Machine à états du jeu :
    menu → playing → (paused) → gameover | victory → menu / nouvelle partie
                  ↘ sous-états de `playing` : fight, clear, finale, dying
"""
import json
import math
import os
import random
import sys

import pygame
from pygame.math import Vector2

from settings import *
from utils import SoundBank, draw_text, blit_glow
from effects import Starfield, ParticleSystem, FloatingText, ScreenShake, make_background
from player import Player
from enemy import Drone, Chaser, Shooter, Tank, Boss
from level import LevelManager
from powerup import PowerUp, POWERUP_INFO, powerup_image, random_kind
from ui import HUD, Menu, Banner, panel, draw_title

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_PATH = os.path.join(BASE_DIR, HIGHSCORE_FILE)


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        flags = pygame.SCALED | pygame.RESIZABLE
        try:
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT), flags, vsync=1)
        except (pygame.error, TypeError):
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.canvas = pygame.Surface((WIDTH, HEIGHT)).convert()
        self.clock = pygame.time.Clock()

        self.sound = SoundBank()
        self.sound.start_music()

        # --- ressources générées
        self.backgrounds = [make_background(lv["bg"], i) for i, lv in enumerate(LEVELS)]
        self.vignette = self._make_vignette()
        self.help_icons = self._make_help_icons()

        # --- systèmes
        self.starfield = Starfield()
        self.fx = ParticleSystem()
        self.shake = ScreenShake()
        self.hud = HUD()
        self.texts = []
        self.flash_alpha, self.flash_color = 0.0, WHITE
        self.clock_t = 0.0                  # horloge d'animation (ne s'arrête jamais)

        # --- groupes de sprites
        self.enemies = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()

        self.high_score = self.load_high_score()
        self.record_at_start = self.high_score
        self.menu_ship = Player()

        move, ok = (lambda: self.sound.play("select", 0.6)), (lambda: self.sound.play("confirm"))
        self.main_menu = Menu([("JOUER", "play"), ("COMMENT JOUER", "help"), ("QUITTER", "quit")], move, ok)
        self.pause_menu = Menu([("REPRENDRE", "resume"), ("RECOMMENCER", "restart"),
                                ("MENU PRINCIPAL", "menu")], move, ok, size=42, spacing=58)
        self.end_menu = Menu([("REJOUER", "restart"), ("MENU PRINCIPAL", "menu")], move, ok,
                             size=40, spacing=54)

        self.state = "menu"
        self.reset_run()

    # ------------------------------------------------------------------ #
    # Données persistantes
    # ------------------------------------------------------------------ #
    @staticmethod
    def load_high_score():
        try:
            with open(SAVE_PATH, "r", encoding="utf-8") as f:
                return int(json.load(f).get("high_score", 0))
        except (OSError, ValueError, AttributeError):
            return 0

    def save_high_score(self):
        try:
            with open(SAVE_PATH, "w", encoding="utf-8") as f:
                json.dump({"high_score": self.high_score}, f)
        except OSError:
            pass

    # ------------------------------------------------------------------ #
    # Génération d'éléments graphiques
    # ------------------------------------------------------------------ #
    @staticmethod
    def _make_vignette():
        v = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for i in range(70):
            a = int(120 * (1 - i / 70) ** 2)
            pygame.draw.rect(v, (0, 0, 0, a), (i, i, WIDTH - 2 * i, HEIGHT - 2 * i), 1)
        return v

    @staticmethod
    def _make_help_icons():
        d = {"speed": 1.0, "fire": 1.0}
        icons = []
        for name, obj, pts, note in (
                ("Drone", Drone(0, 0, d), SCORE["drone"], "Ondule, en formation"),
                ("Kamikaze", Chaser(0, 0, d), SCORE["chaser"], "Fonce sur vous"),
                ("Tireur", Shooter(0, 0, d), SCORE["shooter"], "Tire sur vous"),
                ("Blindé", Tank(0, 0, d), SCORE["tank"], "Très résistant"),
                ("Amiral", Boss(d), SCORE["boss"], "Boss final")):
            img = obj.base_image
            scale = min(1.0, 84 / img.get_height(), 130 / img.get_width())
            if scale < 1:
                img = pygame.transform.smoothscale(
                    img, (int(img.get_width() * scale), int(img.get_height() * scale)))
            icons.append((name, img, pts, note))
        return icons

    # ------------------------------------------------------------------ #
    # Partie
    # ------------------------------------------------------------------ #
    def reset_run(self):
        self.score = 0
        self.kills = 0
        self.shots_fired = 0
        self.shots_hit = 0
        self.chain = 0
        self.combo_timer = 0.0
        self.play_time = 0.0
        self.time = 0.0
        self.new_record = False
        self.player = Player()
        self.level_index = 0
        self.cfg = LEVELS[0]
        self.level = LevelManager(0)
        self.boss = None
        self.finale_boss = None
        self.banner = None
        self.sub, self.sub_timer = "fight", 0.0
        self.warned = False
        self.damage_taken = False
        self.enemy_shoot_cd = 0.0
        self.hud.reset(0)

    def new_game(self):
        self.reset_run()
        self.record_at_start = self.high_score
        self.fx.clear()
        self.texts.clear()
        self.start_level(0)
        self.state = "playing"

    def start_level(self, idx):
        self.level_index = idx
        self.cfg = LEVELS[idx]
        self.level = LevelManager(idx)
        for g in (self.enemies, self.player_bullets, self.enemy_bullets, self.powerups):
            g.empty()
        self.boss = self.finale_boss = None
        self.warned = False
        self.damage_taken = False
        self.sub = "fight"
        self.player.respawn_position()
        self.player.invincible = max(self.player.invincible, 1.5)
        accent = self.cfg["bg"][2]
        self.banner = Banner(f"NIVEAU {idx + 1}", self.cfg["name"], 3.2,
                             tuple(min(255, c + 70) for c in accent), (self.cfg["subtitle"],))
        self.sound.play("level_up", 0.7)

    @property
    def multiplier(self):
        return min(COMBO_MAX, 1 + self.chain // COMBO_STEP)

    def add_score(self, pts):
        self.score += pts
        if self.score > self.high_score:
            self.high_score = self.score
        self.new_record = self.score > self.record_at_start

    def end_game(self, victory):
        self.state = "victory" if victory else "gameover"
        self.end_menu.reset()
        self.sound.play("victory" if victory else "game_over")
        self.save_high_score()

    def quit(self):
        self.save_high_score()
        pygame.quit()
        sys.exit()

    # ------------------------------------------------------------------ #
    # Événements
    # ------------------------------------------------------------------ #
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.quit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
                return
            if event.key == pygame.K_m:
                self.sound.toggle_mute()
                return

        st = self.state
        if st == "menu":
            self.do_action(self.main_menu.handle_event(event))
        elif st == "help":
            if (event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_ESCAPE,
                                                               pygame.K_BACKSPACE, pygame.K_KP_ENTER)) \
                    or event.type == pygame.MOUSEBUTTONDOWN:
                self.sound.play("confirm")
                self.state = "menu"
        elif st == "playing":
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.pause()
                elif event.key == pygame.K_b:
                    self.fire_bomb()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                self.fire_bomb()
            elif event.type == getattr(pygame, "WINDOWFOCUSLOST", -1):
                self.pause()
        elif st == "paused":
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.state = "playing"
            else:
                self.do_action(self.pause_menu.handle_event(event))
        elif st in ("gameover", "victory"):
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.do_action("restart")
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.do_action("menu")
            else:
                self.do_action(self.end_menu.handle_event(event))

    def do_action(self, action):
        if action in ("play", "restart"):
            self.new_game()
        elif action == "help":
            self.state = "help"
        elif action == "resume":
            self.state = "playing"
        elif action == "menu":
            self.save_high_score()
            self.state = "menu"
            self.main_menu.reset()
        elif action == "quit":
            self.quit()

    def pause(self):
        self.state = "paused"
        self.pause_menu.reset()
        self.sound.play("select")

    @staticmethod
    def read_input():
        return pygame.key.get_pressed(), pygame.mouse.get_pressed()

    # ------------------------------------------------------------------ #
    # Mise à jour
    # ------------------------------------------------------------------ #
    def update(self, dt):
        self.clock_t += dt
        if self.state != "paused":
            self.starfield.update(dt, 2.2 if self.state == "menu" else 1.0)
            self.fx.update(dt)
            self.shake.update(dt)
            self.flash_alpha = max(0.0, self.flash_alpha - dt * 420)
            for t in self.texts:
                t.update(dt)
            self.texts = [t for t in self.texts if t.life > 0]
        if self.state == "playing":
            self.update_playing(dt)
        self.hud.update(dt, self.score)

    def update_playing(self, dt):
        self.time += dt
        self.play_time += dt
        p = self.player
        keys, buttons = self.read_input()

        # --- joueur
        if self.sub != "dying":
            p.update(dt, keys)
            if keys[pygame.K_SPACE] or buttons[0]:
                new = p.try_shoot(self.time)
                if new:
                    self.player_bullets.add(*new)
                    self.shots_fired += len(new)
                    self.sound.play("shoot", 0.35)
            if random.random() < 0.8:
                self.fx.trail(p.pos + (0, 30), (255, 170, 70))

        # --- combo
        if self.combo_timer > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.chain = 0

        # --- apparition des ennemis
        if self.sub == "fight":
            for e in self.level.update(dt, len(self.enemies)):
                self.enemies.add(e)
                if e.kind == "boss":
                    self.boss = e
            if self.level.boss_warning and not self.warned:
                self.warned = True
                self.sound.play("warning")

        # --- entités
        self.enemy_shoot_cd -= dt
        for e in list(self.enemies):
            bullets = e.update(dt, p.pos, self.time)
            if bullets:
                self.enemy_bullets.add(*bullets)
                if self.enemy_shoot_cd <= 0:
                    self.sound.play("enemy_shoot", 0.3)
                    self.enemy_shoot_cd = 0.12
        self.player_bullets.update(dt)
        self.enemy_bullets.update(dt)
        self.powerups.update(dt)

        if self.boss and self.boss.alive() and self.boss.consume_phase_change():
            self.shake.add(0.8)
            self.flash_alpha, self.flash_color = 120, (255, 80, 80)
            self.sound.play("big_explosion", 0.6)
            self.fx.shockwave(self.boss.pos, 400, (255, 100, 120), 0.8, 8)
            self.texts.append(FloatingText(f"PHASE {self.boss.phase}", (WIDTH / 2, 230), (255, 120, 140), 60, 1.6))

        # --- collisions
        if self.sub != "dying":
            self.handle_collisions()

        # --- sous-états & progression
        if self.sub == "fight":
            if self.level.cleared(len(self.enemies)):
                self.level_cleared()
        elif self.sub == "clear":
            self.sub_timer -= dt
            if self.banner:
                self.banner.update(dt)
            if self.sub_timer <= 0:
                self.start_level(self.level_index + 1)
        elif self.sub == "finale":
            self.sub_timer -= dt
            self.update_finale(dt)
        elif self.sub == "dying":
            self.sub_timer -= dt
            if self.sub_timer <= 0:
                self.end_game(False)

        if self.banner and self.sub != "clear":
            self.banner.update(dt)
            if self.banner.done:
                self.banner = None

    # ------------------------------------------------------------------ #
    # Collisions & effets de jeu
    # ------------------------------------------------------------------ #
    def handle_collisions(self):
        p = self.player

        # tirs du joueur → ennemis
        for b in list(self.player_bullets):
            for e in self.enemies:
                if e.pos.y > 0 and e.collides(b):
                    b.kill()
                    self.shots_hit += 1
                    if e.invulnerable:
                        self.fx.sparks(b.pos, (150, 200, 255), 3)
                    elif e.take_damage(b.damage):
                        self.kill_enemy(e)
                    else:
                        self.fx.sparks(b.pos)
                        self.sound.play("hit", 0.3)
                    break

        # tirs ennemis → joueur
        for b in list(self.enemy_bullets):
            if (b.pos - p.pos).length_squared() < (b.radius + p.radius) ** 2:
                b.kill()
                self.damage_player()

        # corps à corps ennemi ↔ joueur
        for e in list(self.enemies):
            if p.invincible <= 0 and not p.dead and e.collides(p):
                if self.damage_player() and e.kind != "boss":
                    if e.take_damage(6 if e.kind == "tank" else 99):
                        self.kill_enemy(e)

        # bonus
        for pu in list(self.powerups):
            if (pu.pos - p.pos).length_squared() < (pu.radius + 34) ** 2:
                self.collect(pu)

    def damage_player(self):
        p = self.player
        res = p.hit()
        if res is None:
            return False
        self.damage_taken = True
        if res == "shield":
            self.sound.play("shield_break")
            self.fx.shockwave(p.pos, 110, (120, 235, 255), 0.45, 5)
            self.fx.sparks(p.pos, (120, 235, 255), 16)
            self.shake.add(0.3)
        else:
            self.chain, self.combo_timer = 0, 0.0
            self.sound.play("player_hit")
            self.fx.explosion(p.pos, (120, 200, 255), 30, 300, 5)
            self.shake.add(0.7)
            self.flash_alpha, self.flash_color = 130, (255, 40, 40)
            if p.dead:
                self.player_dies()
        return True

    def player_dies(self):
        self.sub, self.sub_timer = "dying", 2.0
        self.fx.explosion(self.player.pos, (120, 200, 255), 70, 420, 8)
        self.sound.play("big_explosion")
        self.shake.add(1.0)

    def kill_enemy(self, e):
        self.chain += 1
        self.combo_timer = COMBO_WINDOW
        mult = self.multiplier
        pts = e.score_value * mult
        self.add_score(pts)
        self.kills += 1
        if e.kind == "boss":
            self.boss_defeated(e)
            return
        big = e.kind == "tank"
        colors = {"drone": (255, 90, 130), "chaser": (190, 120, 255), "shooter": (90, 255, 220),
                  "tank": (255, 170, 70)}
        self.fx.explosion(e.pos, colors.get(e.kind, ORANGE), 42 if big else 24, 300 if big else 250,
                          8 if big else 5)
        self.sound.play("big_explosion" if big else "explosion", 0.7 if big else 0.55)
        self.shake.add(0.4 if big else 0.1)
        self.texts.append(FloatingText(f"+{pts}", e.pos, YELLOW if mult > 1 else WHITE,
                                       26 + 3 * mult))
        if random.random() < DROP_CHANCE.get(e.kind, 0):
            self.powerups.add(PowerUp(e.pos, random_kind()))
        e.kill()

    def collect(self, pu):
        p = self.player
        kind = pu.kind
        applied = {"weapon": p.upgrade_weapon, "shield": p.add_shield,
                   "life": p.add_life, "bomb": p.add_bomb}.get(kind, lambda: False)()
        if applied:
            label = POWERUP_INFO[kind]["name"].upper() + (" +" if kind != "shield" else "")
        else:
            self.add_score(POWERUP_POINTS)
            label = f"+{POWERUP_POINTS}"
        self.sound.play("powerup")
        self.fx.shockwave(p.pos, 70, pu.color, 0.4, 3)
        self.fx.sparks(pu.pos, pu.color, 10)
        self.texts.append(FloatingText(label, p.pos + (0, -40), pu.color, 30, 1.1))
        pu.kill()

    def fire_bomb(self):
        if not self.player.use_bomb():
            return
        p = self.player
        self.sound.play("bomb")
        self.shake.add(0.9)
        self.flash_alpha, self.flash_color = 200, WHITE
        self.fx.shockwave(p.pos, 760, (255, 200, 120), 0.8, 10)
        self.fx.shockwave(p.pos, 520, WHITE, 0.6, 6)
        for b in list(self.enemy_bullets):
            self.fx.sparks(b.pos, (255, 200, 120), 2)
            b.kill()
        for e in list(self.enemies):
            if e.invulnerable or e.pos.y < 0:
                continue
            if e.take_damage(BOMB_BOSS_DAMAGE if e.kind == "boss" else BOMB_DAMAGE):
                self.kill_enemy(e)

    # ------------------------------------------------------------------ #
    # Fin de niveau / boss
    # ------------------------------------------------------------------ #
    def award_level_bonus(self):
        base = LEVEL_BONUS * (self.level_index + 1) + self.player.lives * LIFE_BONUS
        lines = [f"Bonus de niveau : +{base}"]
        if not self.damage_taken:
            base += NO_DAMAGE_BONUS
            lines.append(f"Sans dégâts : +{NO_DAMAGE_BONUS}")
        self.add_score(base)
        return lines

    def level_cleared(self):
        lines = self.award_level_bonus()
        self.enemy_bullets.empty()
        self.banner = Banner("SECTEUR NETTOYÉ", "", 3.4, GREEN, lines)
        self.sub, self.sub_timer = "clear", 3.4
        self.sound.play("level_up")

    def boss_defeated(self, boss):
        self.finale_boss = boss
        self.boss = None
        boss.kill()
        self.enemy_bullets.empty()
        self.sub, self.sub_timer = "finale", 3.4
        self.shake.add(1.0)
        self.flash_alpha, self.flash_color = 220, WHITE
        self.sound.play("big_explosion")

    def update_finale(self, dt):
        b = self.finale_boss
        b.hit_timer = 0.08
        b.t += dt
        if random.random() < dt * 14:
            pos = b.pos + (random.uniform(-110, 110), random.uniform(-60, 60))
            self.fx.explosion(pos, random.choice(((255, 170, 60), (255, 90, 130), (255, 230, 150))),
                              22, 280, 6)
            self.sound.play("explosion", 0.5)
            self.shake.add(0.25)
        if self.sub_timer <= 0:
            self.fx.explosion(b.pos, (255, 230, 170), 120, 600, 10)
            self.shake.add(1.0)
            self.flash_alpha, self.flash_color = 255, WHITE
            self.award_level_bonus()
            self.finale_boss = None
            self.end_game(True)

    # ------------------------------------------------------------------ #
    # Affichage
    # ------------------------------------------------------------------ #
    def draw_world(self, surf):
        surf.blit(self.backgrounds[self.level_index if self.state != "menu" else 0], (0, 0))
        self.starfield.draw(surf)
        for pu in self.powerups:
            pu.draw(surf)
        for e in self.enemies:
            e.draw(surf)
        if self.finale_boss:
            self.finale_boss.draw(surf)
        for b in self.player_bullets:
            blit_glow(surf, b.pos, 22, (30, 140, 220), 0.7)
        self.player_bullets.draw(surf)
        for b in self.enemy_bullets:
            blit_glow(surf, b.pos, 20, (210, 30, 70), 0.6)
        self.enemy_bullets.draw(surf)
        self.player.draw(surf, self.clock_t)
        self.fx.draw(surf)
        for t in self.texts:
            t.draw(surf)
        surf.blit(self.vignette, (0, 0))

    def draw_menu(self, surf):
        t = self.clock_t
        surf.blit(self.backgrounds[0], (0, 0))
        self.starfield.draw(surf)
        draw_title(surf, t)
        self.main_menu.draw(surf, WIDTH // 2, 345, t)
        ship = self.menu_ship
        ship.pos = Vector2(WIDTH / 2, 625 + math.sin(t * 2) * 8)
        ship.draw(surf, t)
        draw_text(surf, f"MEILLEUR SCORE : {self.high_score:07d}", 28, YELLOW, (WIDTH // 2, 548))
        draw_text(surf, "Haut / Bas ou souris pour choisir  ·  Entrée pour valider  ·  M : son  ·  F11 : plein écran",
                  20, GREY, (WIDTH // 2, HEIGHT - 20), shadow=False)
        surf.blit(self.vignette, (0, 0))

    def draw_help(self, surf):
        t = self.clock_t
        surf.blit(self.backgrounds[0], (0, 0))
        self.starfield.draw(surf)
        draw_text(surf, "COMMENT JOUER", 70, CYAN, (WIDTH // 2, 56))

        panel(surf, (40, 100, 430, 270))
        draw_text(surf, "COMMANDES", 30, YELLOW, (60, 124), "midleft")
        rows = [("Flèches / WASD", "Se déplacer"), ("Espace / clic gauche", "Tirer (maintenir)"),
                ("B / clic droit", "Lancer une bombe"), ("P / Échap", "Pause"),
                ("M", "Couper / remettre le son"), ("F11", "Plein écran")]
        for i, (k, d) in enumerate(rows):
            y = 168 + i * 34
            draw_text(surf, k, 24, CYAN, (60, y), "midleft", shadow=False)
            draw_text(surf, d, 24, WHITE, (260, y), "midleft", shadow=False)

        panel(surf, (490, 100, 430, 270))
        draw_text(surf, "BONUS", 30, YELLOW, (510, 124), "midleft")
        for i, kind in enumerate(POWERUP_INFO):
            y = 168 + i * 40
            info = POWERUP_INFO[kind]
            blit_glow(surf, (530, y), 26, info["color"], 0.5)
            surf.blit(powerup_image(kind), powerup_image(kind).get_rect(center=(530, y)))
            draw_text(surf, info["name"], 24, info["color"], (565, y - 9), "midleft", shadow=False)
            draw_text(surf, info["desc"], 19, GREY, (565, y + 10), "midleft", shadow=False)

        panel(surf, (40, 390, 880, 200))
        draw_text(surf, "ENNEMIS", 30, YELLOW, (60, 412), "midleft")
        colw = 880 // len(self.help_icons)
        for i, (name, img, pts, note) in enumerate(self.help_icons):
            cx = 40 + colw * i + colw // 2
            surf.blit(img, img.get_rect(center=(cx, 490 + math.sin(t * 2 + i) * 3)))
            draw_text(surf, name, 24, WHITE, (cx, 545), shadow=False)
            draw_text(surf, f"{pts} pts · {note}", 17, GREY, (cx, 570), shadow=False)

        draw_text(surf, "Enchaîne les éliminations pour monter le COMBO (x5 max) · un coup fait perdre un niveau d'arme",
                  21, ORANGE, (WIDTH // 2, 625), shadow=False)
        alpha = int(150 + 105 * math.sin(t * 4))
        draw_text(surf, "Appuie sur Entrée pour revenir", 26, WHITE, (WIDTH // 2, 678), alpha=alpha)

    def draw_overlay(self, surf, alpha):
        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill((0, 0, 10, alpha))
        surf.blit(ov, (0, 0))

    def draw_end(self, surf, victory):
        t = self.clock_t
        self.draw_overlay(surf, 170)
        col = (255, 215, 80) if victory else (255, 80, 90)
        panel(surf, (WIDTH // 2 - 270, 110, 540, 530), alpha=215, border=col)
        title = "VICTOIRE !" if victory else "GAME OVER"
        blit_glow(surf, (WIDTH // 2, 190), 150, tuple(c // 3 for c in col), 0.8)
        draw_text(surf, title, 104, col, (WIDTH // 2, 190))
        if victory:
            draw_text(surf, "La flotte ennemie est vaincue. Bravo, pilote !", 26, WHITE, (WIDTH // 2, 252))
        else:
            draw_text(surf, f"Tu as atteint le niveau {self.level_index + 1}", 26, WHITE, (WIDTH // 2, 252))
        acc = 100 * self.shots_hit / self.shots_fired if self.shots_fired else 0
        mins, secs = divmod(int(self.play_time), 60)
        stats = [("Score", f"{self.score:,}".replace(",", " ")),
                 ("Meilleur score", f"{self.high_score:,}".replace(",", " ")),
                 ("Éliminations", str(self.kills)),
                 ("Précision", f"{acc:.0f} %"),
                 ("Temps de jeu", f"{mins:02d}:{secs:02d}")]
        for i, (k, v) in enumerate(stats):
            y = 305 + i * 38
            draw_text(surf, k, 28, GREY, (WIDTH // 2 - 200, y), "midleft", shadow=False)
            draw_text(surf, v, 32, WHITE, (WIDTH // 2 + 200, y), "midright")
        if self.new_record:
            pulse = 1 + 0.08 * math.sin(t * 8)
            draw_text(surf, "NOUVEAU RECORD !", int(38 * pulse), YELLOW, (WIDTH // 2, 518))
        self.end_menu.draw(surf, WIDTH // 2, 562 if not self.new_record else 568, t)
        draw_text(surf, "R : rejouer  ·  Échap : menu", 18, GREY, (WIDTH // 2, 622), shadow=False)

    def draw(self):
        c = self.canvas
        st = self.state
        if st == "menu":
            self.draw_menu(c)
        elif st == "help":
            self.draw_help(c)
        else:
            self.draw_world(c)
            self.hud.draw(c, self, self.clock_t)
            if self.banner:
                self.banner.draw(c)
            if self.level.boss_warning and st == "playing":
                a = 0.5 + 0.5 * math.sin(self.clock_t * 9)
                draw_text(c, "ALERTE", 96, (255, 60, 70), (WIDTH // 2, 290), alpha=int(120 + 135 * a))
                draw_text(c, "VAISSEAU AMIRAL DÉTECTÉ", 36, WHITE, (WIDTH // 2, 352), alpha=int(120 + 135 * a))
            if self.flash_alpha > 0:
                ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                ov.fill((*self.flash_color, int(self.flash_alpha)))
                c.blit(ov, (0, 0))
            if st == "paused":
                self.draw_overlay(c, 150)
                draw_text(c, "PAUSE", 110, CYAN, (WIDTH // 2, 230))
                self.pause_menu.draw(c, WIDTH // 2, 360, self.clock_t)
            elif st in ("gameover", "victory"):
                self.draw_end(c, st == "victory")

        self.screen.fill(BLACK)
        off = self.shake.offset if st in ("playing", "gameover", "victory") else (0, 0)
        self.screen.blit(c, (round(off[0]), round(off[1])))
        pygame.display.flip()

    # ------------------------------------------------------------------ #
    def run(self):
        while True:
            dt = min(self.clock.tick(FPS) / 1000.0, 1 / 30)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.draw()


if __name__ == "__main__":
    Game().run()
