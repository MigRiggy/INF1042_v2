# NÉBULEUSE — Défenseur de l'espace

Shoot'em up 2D en Python / Pygame. Aucun fichier image ou son externe : tous les graphismes
et les sons sont générés par le code.

## Lancer le jeu
```bash
pip install -r requirements.txt
python main.py
```

## Commandes
| Action | Touches |
|---|---|
| Se déplacer | Flèches ou WASD |
| Tirer (maintenir) | Espace ou clic gauche |
| Bombe | B ou clic droit |
| Pause | P ou Échap |
| Son / Plein écran | M / F11 |

## Mécaniques
- **3 niveaux** de difficulté croissante (vitesse, cadence de tir, types d'ennemis) ; le niveau 3 se termine par un **boss à 3 phases**.
- **Ennemis** : Drone (formations), Kamikaze (se dirige vers vous), Tireur (tir visé), Blindé (tir en éventail), Amiral (boss).
- **Collisions** : tirs ↔ ennemis (dégâts / élimination / points), tirs ennemis ↔ joueur (perte de vie), contact ennemi ↔ joueur, ramassage de bonus.
- **Bonus** : Arme (4 niveaux), Bouclier, Vie, Bombe, Points.
- **Score** avec **combo** (jusqu'à ×5), bonus de fin de niveau, bonus « sans dégâts », meilleur score sauvegardé (`highscore.json`).
- **Écrans** : titre, aide, jeu (HUD), pause, Game Over et Victoire avec statistiques et **rejouer**.

## Structure du code
| Fichier | Rôle |
|---|---|
| `main.py` | Classe `Game` : machine à états, boucle principale, collisions, affichage des écrans |
| `settings.py` | Constantes d'équilibrage et configuration des niveaux (`LEVELS`) |
| `player.py` | `Player(Sprite)` : déplacement, armes, bouclier, bombes, vies |
| `enemy.py` | `Enemy(Sprite)` + `Drone`, `Chaser`, `Shooter`, `Tank`, `Boss` (héritage / polymorphisme) |
| `projectile.py` | `Bullet(Sprite)` : tirs du joueur et des ennemis |
| `powerup.py` | `PowerUp(Sprite)` : bonus récupérables |
| `level.py` | `LevelManager` : apparition des ennemis, formations, boss |
| `effects.py` | Fond étoilé, nébuleuse, particules, ondes de choc, secousse d'écran |
| `ui.py` | `HUD`, `Menu`, `Banner`, panneaux |
| `utils.py` | Texte, halos lumineux, synthèse sonore (`SoundBank`) |
