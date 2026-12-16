"""utils.py — Fonctions utilitaires : texte, halos lumineux et synthèse sonore.

Le jeu n'utilise AUCUN fichier externe (image ou son) : tout est généré par le
code au démarrage. Le projet est donc autonome et facile à rendre.
"""
import array
import math
import random

import pygame

# --------------------------------------------------------------------------- #
# Texte
# --------------------------------------------------------------------------- #
_font_cache = {}
_gradient_cache = {}


def get_font(size):
    if size not in _font_cache:
        _font_cache[size] = pygame.font.Font(None, size)
    return _font_cache[size]


def draw_text(surf, text, size, color, pos, anchor="center", shadow=True, alpha=255):
    """Affiche du texte (avec ombre portée) et renvoie son rectangle."""
    font = get_font(size)
    img = font.render(text, True, color)
    rect = img.get_rect(**{anchor: pos})
    if shadow:
        sh = font.render(text, True, (0, 0, 0))
        sh.set_alpha(min(alpha, 170))
        surf.blit(sh, rect.move(2, 2))
    if alpha < 255:
        img.set_alpha(alpha)
    surf.blit(img, rect)
    return rect


def gradient_text(text, size, top, bottom):
    """Texte avec dégradé vertical (mis en cache)."""
    key = (text, size, top, bottom)
    if key not in _gradient_cache:
        img = get_font(size).render(text, True, (255, 255, 255)).convert_alpha()
        w, h = img.get_size()
        grad = pygame.Surface((w, h))
        for y in range(h):
            t = y / max(1, h - 1)
            c = [int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)]
            pygame.draw.line(grad, c, (0, y), (w, y))
        img.blit(grad, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        _gradient_cache[key] = img
    return _gradient_cache[key]


def lerp_color(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# --------------------------------------------------------------------------- #
# Halos lumineux (à dessiner en mode additif)
# --------------------------------------------------------------------------- #
_glow_cache = {}


def glow(radius, color, intensity=1.0):
    """Surface noire avec un dégradé radial. À blitter avec BLEND_RGB_ADD."""
    key = (radius, color, round(intensity, 2))
    if key not in _glow_cache:
        s = pygame.Surface((radius * 2, radius * 2))
        step = 1 if radius < 60 else 3
        for r in range(radius, 0, -step):
            f = (1 - r / radius) ** 2 * intensity
            c = tuple(min(255, int(ch * f)) for ch in color)
            pygame.draw.circle(s, c, (radius, radius), r)
        _glow_cache[key] = s
    return _glow_cache[key]


def blit_glow(surf, center, radius, color, intensity=1.0):
    surf.blit(glow(radius, color, intensity),
              (center[0] - radius, center[1] - radius),
              special_flags=pygame.BLEND_RGB_ADD)


# --------------------------------------------------------------------------- #
# Synthèse sonore
# --------------------------------------------------------------------------- #
SAMPLE_RATE = 22050


def _wave(kind, phase):
    p = phase % 1.0
    if kind == "sine":
        return math.sin(phase * 2 * math.pi)
    if kind == "square":
        return 0.6 if p < 0.5 else -0.6
    if kind == "saw":
        return 2 * p - 1
    if kind == "triangle":
        return 4 * abs(p - 0.5) - 1
    return random.uniform(-1, 1)  # noise


def synth(freq, duration, volume=0.5, kind="square", freq_end=None, decay=4.0):
    """Génère une liste d'échantillons (floats entre -1 et 1)."""
    n = int(SAMPLE_RATE * duration)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / n
        f = freq if freq_end is None else freq + (freq_end - freq) * t
        phase += f / SAMPLE_RATE
        attack = min(1.0, i / 120)
        out[i] = _wave(kind, phase) * math.exp(-decay * t) * attack * volume
    return out


def mix(*tracks):
    n = max(len(t) for t in tracks)
    out = [0.0] * n
    for t in tracks:
        for i, v in enumerate(t):
            out[i] += v
    return out


def seq(notes, kind="square", length=0.08, volume=0.3, decay=3.0):
    out = []
    for f in notes:
        out += synth(f, length, volume, kind, decay=decay)
    return out


def to_sound(samples):
    buf = array.array("h", (int(max(-1.0, min(1.0, s)) * 32767) for s in samples))
    return pygame.mixer.Sound(buffer=buf.tobytes())


class SoundBank:
    """Charge / génère tous les sons. Si l'audio est indisponible, le jeu continue en silence."""

    def __init__(self):
        self.enabled = False
        self.muted = False
        self.sounds = {}
        self.music = None
        try:
            if pygame.mixer.get_init():
                pygame.mixer.quit()
            pygame.mixer.init(SAMPLE_RATE, -16, 1, 512, allowedchanges=0)
            pygame.mixer.set_num_channels(20)
            self.enabled = True
        except (pygame.error, TypeError):
            return
        self._build()

    # -- construction -------------------------------------------------------
    def _build(self):
        S = self.sounds
        S["shoot"] = to_sound(synth(900, 0.09, 0.16, "square", 320, 5))
        S["enemy_shoot"] = to_sound(synth(340, 0.14, 0.14, "saw", 140, 4))
        S["hit"] = to_sound(synth(220, 0.05, 0.22, "noise", None, 8))
        S["explosion"] = to_sound(mix(synth(0, 0.38, 0.45, "noise", None, 5),
                                      synth(140, 0.38, 0.5, "sine", 40, 4)))
        S["big_explosion"] = to_sound(mix(synth(0, 1.0, 0.55, "noise", None, 3),
                                          synth(110, 1.0, 0.6, "sine", 30, 3)))
        S["player_hit"] = to_sound(mix(synth(0, 0.45, 0.5, "noise", None, 4),
                                       synth(260, 0.45, 0.35, "saw", 50, 3)))
        S["shield_break"] = to_sound(synth(1200, 0.3, 0.3, "triangle", 200, 4))
        S["powerup"] = to_sound(seq([523, 659, 784, 1047], "triangle", 0.07, 0.35))
        S["bomb"] = to_sound(mix(synth(0, 0.9, 0.5, "noise", None, 2.5),
                                 synth(220, 0.9, 0.6, "sine", 30, 2.5)))
        S["level_up"] = to_sound(seq([392, 523, 659, 784, 1047], "triangle", 0.1, 0.35))
        S["victory"] = to_sound(seq([523, 659, 784, 1047, 784, 1047, 1319], "triangle", 0.14, 0.38))
        S["game_over"] = to_sound(seq([392, 330, 262, 196], "saw", 0.22, 0.25, 2))
        S["select"] = to_sound(synth(700, 0.05, 0.2, "square", 900, 6))
        S["confirm"] = to_sound(seq([600, 900], "square", 0.06, 0.22))
        S["warning"] = to_sound(seq([140, 100, 140, 100, 140, 100], "saw", 0.28, 0.32, 1.5))
        self._build_music()

    def _build_music(self):
        """Petite boucle d'ambiance (arpèges Am – F – C – G)."""
        chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63),
                  (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]
        step = 0.22
        pattern = [0, 1, 2, 3, 2, 1, 2, 3]
        total = int(SAMPLE_RATE * step * len(pattern) * len(chords))
        out = [0.0] * total
        for ci, (r, t, f) in enumerate(chords):
            notes = [r, t, f, r * 2]
            base = ci * len(pattern) * step
            for ni, idx in enumerate(pattern):
                self._add_note(out, base + ni * step, notes[idx], 0.42, 0.10, "triangle", 5)
            self._add_note(out, base, r / 2, step * len(pattern), 0.16, "sine", 1.2)
        self.music = to_sound(out)
        self.music.set_volume(0.55)

    @staticmethod
    def _add_note(out, start, freq, dur, vol, kind, decay):
        total = len(out)
        s0 = int(start * SAMPLE_RATE)
        n = int(dur * SAMPLE_RATE)
        for i in range(n):
            t = i / n
            v = _wave(kind, freq * i / SAMPLE_RATE) * math.exp(-decay * t) * vol
            v *= min(1.0, i / 200)
            out[(s0 + i) % total] += v   # le modulo fait « boucler » la fin de note

    # -- utilisation --------------------------------------------------------
    def play(self, name, volume=1.0):
        if self.enabled and not self.muted and name in self.sounds:
            snd = self.sounds[name]
            snd.set_volume(volume)
            snd.play()

    def start_music(self):
        if self.enabled and self.music:
            self.music.play(loops=-1)

    def toggle_mute(self):
        self.muted = not self.muted
        if self.enabled:
            pygame.mixer.pause() if self.muted else pygame.mixer.unpause()
