"""level.py — LevelManager : fait apparaître les ennemis (seuls, en formation, boss)
selon la configuration du niveau définie dans settings.LEVELS."""
import random

from settings import *
from enemy import Drone, Chaser, Shooter, Tank, Boss


class LevelManager:
    def __init__(self, index):
        self.index = index
        self.cfg = LEVELS[index]
        self.diff = {"speed": self.cfg["speed"], "fire": self.cfg["fire"]}
        self.total = self.cfg["total"]
        self.spawned = 0
        self.timer = 2.4                 # délai avant la première vague
        self.boss_spawned = False
        self.boss_warning = False
        self.boss_timer = 3.2

    # -- API ----------------------------------------------------------------
    def update(self, dt, alive):
        """Renvoie la liste des nouveaux ennemis à ajouter au jeu."""
        new = []
        if self.spawned < self.total:
            self.timer -= dt
            if self.timer <= 0:
                new = self._spawn_group()
                self.timer = random.uniform(*self.cfg["interval"]) + 0.35 * (len(new) - 1)
        elif self.cfg["boss"] and not self.boss_spawned and alive == 0:
            self.boss_warning = True
            self.boss_timer -= dt
            if self.boss_timer <= 0:
                self.boss_warning = False
                self.boss_spawned = True
                new = [Boss(self.diff)]
        return new

    def cleared(self, alive):
        """Niveau sans boss terminé : tous les ennemis sont apparus puis éliminés / partis."""
        return not self.cfg["boss"] and self.spawned >= self.total and alive == 0

    def progress(self, alive):
        done = self.spawned - alive
        return max(0.0, min(1.0, done / self.total))

    # -- génération ---------------------------------------------------------
    def _spawn_group(self):
        remaining = self.total - self.spawned
        w = self.cfg["weights"]
        if remaining >= 4 and random.random() < self.cfg["formation_chance"]:
            group = self._formation(min(5, remaining))
        else:
            kinds, weights = zip(*w.items())
            group = [self._make(random.choices(kinds, weights)[0])]
        self.spawned += len(group)
        return group

    def _make(self, kind):
        d = self.diff
        if kind == "drone":
            amp = random.uniform(30, 100)
            return Drone(random.uniform(amp + 40, WIDTH - amp - 40), -40, d, amp=amp)
        if kind == "chaser":
            return Chaser(random.uniform(60, WIDTH - 60), -40, d)
        if kind == "shooter":
            return Shooter(random.uniform(80, WIDTH - 80), -50, d)
        return Tank(random.uniform(130, WIDTH - 130), -70, d)

    def _formation(self, n):
        """Ligne ou « V » de drones qui ondulent ensemble."""
        d = self.diff
        amp, freq = 55, 1.8
        spacing = 72
        span = spacing * (n - 1)
        cx = random.uniform(span / 2 + amp + 50, WIDTH - span / 2 - amp - 50)
        shape = random.choice(("line", "v"))
        group = []
        for i in range(n):
            x = cx - span / 2 + i * spacing
            y = -40 - (abs(i - (n - 1) / 2) * 42 if shape == "v" else 0)
            drone = Drone(x, y, d, amp=amp, phase=0.0, freq=freq)
            drone.speed = 135 * d["speed"]     # même vitesse pour garder la forme
            group.append(drone)
        return group
