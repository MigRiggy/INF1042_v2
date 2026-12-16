"""settings.py — Paramètres globaux, constantes d'équilibrage et configuration des niveaux.

Tout ce qui sert à « régler » le jeu (vitesse, vies, difficulté, couleurs)
se trouve ici : on peut équilibrer le jeu sans toucher au reste du code.
"""

# --------------------------------------------------------------------------- #
# Fenêtre
# --------------------------------------------------------------------------- #
WIDTH, HEIGHT = 960, 720
FPS = 60
TITLE = "NÉBULEUSE — Défenseur de l'espace"
HIGHSCORE_FILE = "highscore.json"

# --------------------------------------------------------------------------- #
# Couleurs
# --------------------------------------------------------------------------- #
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
CYAN = (90, 225, 255)
YELLOW = (255, 215, 80)
ORANGE = (255, 150, 50)
RED = (255, 70, 80)
GREEN = (110, 255, 160)
PURPLE = (170, 110, 255)
GREY = (150, 160, 185)
DARK_GREY = (60, 70, 100)
UI_BG = (8, 12, 30)

# --------------------------------------------------------------------------- #
# Joueur
# --------------------------------------------------------------------------- #
PLAYER_SPEED = 400            # pixels / seconde
PLAYER_ACCEL = 14.0           # « souplesse » des déplacements (plus grand = plus nerveux)
PLAYER_START_LIVES = 3
PLAYER_MAX_LIVES = 5
PLAYER_FIRE_DELAY = 0.16      # secondes entre deux tirs
PLAYER_INVINCIBLE_TIME = 2.0  # invincibilité après un coup
PLAYER_START_BOMBS = 2
PLAYER_MAX_BOMBS = 4
PLAYER_MAX_WEAPON = 4
PLAYER_HIT_RADIUS = 9         # petite zone de collision = jeu plus « juste »

BULLET_SPEED = 820
ENEMY_BULLET_SPEED = 250

BOMB_DAMAGE = 12
BOMB_BOSS_DAMAGE = 40

# --------------------------------------------------------------------------- #
# Score & combo
# --------------------------------------------------------------------------- #
SCORE = {"drone": 100, "chaser": 150, "shooter": 250, "tank": 500, "boss": 5000}
COMBO_WINDOW = 2.5            # secondes pour enchaîner une élimination
COMBO_STEP = 3                # éliminations nécessaires pour monter d'un cran
COMBO_MAX = 5
POWERUP_POINTS = 500
LEVEL_BONUS = 1000            # × numéro du niveau
NO_DAMAGE_BONUS = 1500
LIFE_BONUS = 500              # par vie restante

# --------------------------------------------------------------------------- #
# Ennemis
# --------------------------------------------------------------------------- #
BOSS_HP = 420

# Probabilité de laisser un bonus à la mort
DROP_CHANCE = {"drone": 0.08, "chaser": 0.12, "shooter": 0.22, "tank": 0.65}
DROP_WEIGHTS = {"weapon": 30, "shield": 20, "life": 10, "bomb": 17, "points": 23}

# --------------------------------------------------------------------------- #
# Niveaux — progression de difficulté claire
# --------------------------------------------------------------------------- #
LEVELS = [
    {
        "name": "Ceinture de débris",
        "subtitle": "Les éclaireurs ennemis approchent.",
        "total": 22,
        "interval": (1.1, 1.7),
        "weights": {"drone": 0.78, "chaser": 0.22},
        "speed": 1.0,
        "fire": 1.0,
        "formation_chance": 0.25,
        "boss": False,
        "bg": ((6, 8, 26), (14, 30, 80), (50, 110, 230)),
    },
    {
        "name": "Nébuleuse pourpre",
        "subtitle": "Des tireurs d'élite protègent le secteur.",
        "total": 32,
        "interval": (0.85, 1.35),
        "weights": {"drone": 0.38, "chaser": 0.24, "shooter": 0.38},
        "speed": 1.12,
        "fire": 1.2,
        "formation_chance": 0.3,
        "boss": False,
        "bg": ((16, 6, 30), (44, 14, 70), (190, 70, 230)),
    },
    {
        "name": "Cœur de la flotte",
        "subtitle": "Le vaisseau amiral vous attend.",
        "total": 36,
        "interval": (0.65, 1.1),
        "weights": {"drone": 0.24, "chaser": 0.24, "shooter": 0.28, "tank": 0.24},
        "speed": 1.22,
        "fire": 1.4,
        "formation_chance": 0.3,
        "boss": True,
        "bg": ((26, 6, 12), (64, 14, 26), (240, 70, 60)),
    },
]
