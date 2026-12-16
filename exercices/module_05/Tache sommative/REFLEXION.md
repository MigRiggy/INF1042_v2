# Bilan et réflexion — NÉBULEUSE

> **À personnaliser avant la remise** : les passages marqués ✏️ doivent refléter ta propre expérience
> (ce que tu as demandé à l'IA, les bogues que TU as rencontrés, ce que tu as modifié toi-même).

## 1. Description du projet
NÉBULEUSE est un shoot'em up spatial 2D : le joueur pilote un vaisseau, élimine des vagues d'ennemis sur
3 niveaux et affronte un boss final. Le jeu comprend un écran titre, un écran d'aide, une pause, un écran de
Game Over et un écran de Victoire, tous deux avec possibilité de rejouer.

## 2. Choix de conception
- **POO et héritage** : `Player`, `Enemy`, `Bullet` et `PowerUp` héritent de `pygame.sprite.Sprite`.
  `Drone`, `Chaser`, `Shooter`, `Tank` et `Boss` héritent de `Enemy` et redéfinissent `behave()` :
  chaque ennemi a son comportement, mais `Game` les traite tous de la même façon (polymorphisme).
- **Séparation des responsabilités** : `settings.py` (équilibrage), `level.py` (apparitions),
  `effects.py` (visuels), `ui.py` (interface), `main.py` (logique de jeu et états).
- **Machine à états** : `menu → playing → paused → gameover / victory`, avec des sous-états
  (`fight`, `clear`, `finale`, `dying`) pour gérer les transitions sans dupliquer le code.
- **Déplacements indépendants du framerate** : tout est multiplié par `dt` (secondes écoulées).
- **Collisions par cercles** : zone de collision du joueur volontairement petite (9 px) pour que le jeu paraisse juste.
- **Progression** : chaque niveau a ses paramètres dans `LEVELS` (nombre d'ennemis, types, vitesse, cadence de tir).
  Le jeu est donc équilibré en modifiant des données, pas du code.
- **Sans fichiers externes** : sprites dessinés avec `pygame.draw`, sons synthétisés (ondes + enveloppes) :
  le projet fonctionne partout, sans problème de chemins ni de droits d'auteur.
- **Game feel** : secousse d'écran, particules, ondes de choc, combo, invincibilité clignotante, score animé.

## 3. Utilisation de l'IA ✏️
- *Ce que j'ai demandé à l'IA* : (ex. générer la structure des fichiers, le système de niveaux, le boss…)
- *Ce que l'IA a bien fait* : (ex. architecture claire, code commenté, effets visuels)
- *Ce que j'ai dû corriger, ajuster ou refuser* : (ex. valeurs d'équilibrage, difficulté, textes)
- *Ce que j'ai compris grâce à ce projet* : (ex. héritage, `dt`, groupes de sprites, états de jeu)
- *Limites de l'IA observées* : (ex. elle ne « sent » pas la difficulté : il faut jouer et ajuster)

## 4. Débogage ✏️
Décris 2 ou 3 problèmes réels que tu as rencontrés et comment tu les as résolus. Exemples de pistes
(à remplacer par TES cas) :
| Problème | Cause | Solution |
|---|---|---|
| (ex. le son ne se lance pas) | (ex. mixeur déjà initialisé par `pygame.init()`) | (ex. `mixer.quit()` puis `mixer.init(...)`) |
| (ex. un ennemi touché hors de l'écran) | (ex. tirs actifs au-dessus de l'écran) | (ex. condition `pos.y > 0`) |

J'ai aussi testé le jeu automatiquement (mode sans affichage) : un script simule un joueur qui traverse les
3 niveaux, bat le boss, perd toutes ses vies, met en pause et relance une partie, pour vérifier l'absence de plantage.

## 5. Améliorations possibles
Sauvegarde d'un classement (top 5), nouveaux ennemis, musique par niveau, manette, sprites dessinés à la main.

## 6. Auto-évaluation
- [x] Le jeu s'exécute sans plantage ; écrans de démarrage, de jeu et de fin
- [x] Progression sur 3 niveaux (+ boss)
- [x] Code structuré en POO sur plusieurs fichiers
- [ ] Démonstration orale préparée ✏️
