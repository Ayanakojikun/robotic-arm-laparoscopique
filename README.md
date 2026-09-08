# LapCamHolder — Bras robotique porte-caméra de laparoscopie

**Projet de Fin d'Année (PFA) — Génie Biomédical, UM6SS (Rabat)**  
Un banc didactique de bras robotique pour l'assistance à la caméra en chirurgie laparoscopique, commandé par manette.

Co-auteurs : **Azzeddine Ibnouchaikh**, **Youssef Sekouri**, Yassine Jaadi — UM6SS, année universitaire 2025-2026

---

## Résumé

Le **LapCamHolder** remplace la tenue manuelle de l'endoscope en laparoscopie par un bras robotique à faible coût (~150 $), contrôlé par une manette PlayStation. Un assistant humain traditionnellement dédié à la tenue de l'endoscope est ainsi libéré.

---

## Architecture du système

### Chaîne de commande

```
Raspberry Pi 4  →  Arduino Uno  →  PCA9685 (I2C)  →  Servomoteurs
                      ↓
                  Driver ULN2003  →  Moteur pas à pas 28BYJ-48
```

- **Raspberry Pi 4** : héberge le programme Python, lit la manette, applique le filtrage anti-dérive, et transmet les consignes via liaison série
- **Arduino Uno** : exécute la commande temps réel, décode les angles et pilote la PCA9685 et le driver ULN2003
- **PCA9685** : génération des signaux PWM pour les servomoteurs (bus I2C)
- **ULN2003** : pilotage du moteur pas à pas pour l'insertion/de-retrait de l'endoscope

### Actionneurs

| Articulation | Servomoteur | Tension | Couple |
|---|---|---|---|
| Épaule (la plus chargée) | DS51150 | 12 V | ~150 kg.cm |
| Coude | DS3240 | 5 V | ~40 kg.cm |
| Poignet (bas/haut) | MG996R | 5 V | Standard |
| Poignet (droite/gauche) | MG996R | 5 V | Standard |
| Insertion/de-retrait | 28BYJ-48 (pas à pas) | 5 V | Stepper |

### Mécanique

- **Structure** : tiges en aluminium (légères et rigides) + pièces imprimées en 3D
- **4 segments** (L1: 55 cm, L2: 44 cm, L3: 40 cm, L4: 10 cm) dimensionnés d'après la morphologie abdominale
- **Alimentation** : bloc ATX d'ordinateur récupéré (5 V = 5,1959 V, 12 V = 11,8485 V)
- **Base fixe** (sans motorisation), bras articulé avec poignet multi-articulé

### Logiciel

- **Python (Raspberry Pi)** : lecture manette PlayStation, filtrage anti-dérive (zone morte 0,15), mapping articulation/par joint, communication série
- **Arduino (C++)** : initialisation des actionneurs, position de référence, décodage des consignes, génération PWM
- **Commande directe** : pas de cinématique inverse — chaque articulation est pilotée individuellement
- **Réactivité** : latence négligeable entre manette et bras

---

## Validation

- Tous les actionneurs testés unitairement — fonctionnels
- Contrôle par manette : réactif, sans tremblement au repos (filtrage anti-dérive)
- Maintien sous charge : supporte 300 g (endoscope) sans retombée ni tremblement
- Position stable à l'arrêt : aucune dérive ni relâchement
- Latence : non perceptible

---

## Positionnement vs solutions commerciales

| Critère | da Vinci / FreeHand / AESOP / Versius | **LapCamHolder** |
|---|---|---|
| Coût | 100 000 – 2 000 000 $ | ~150 $ |
| Finalité | Clinique (certifiée CE/FDA) | Didactique |
| Composants | Industriels propriétaires | Accessibles (servos, impression 3D) |
| Contrôle | Console, voix, pédale | Manette + positions préprogrammées |
| Public | Hôpitaux | Étudiants, formation médicale |

---

## Limites et perspectives

- **Limites** : absence de cinématique coordonnée, absence de butées logicielles de sécurité, absence de mesures quantitatives de précision
- **Perspectives** : capteurs de courant pour sécurité, conception démontable/stérilisable, commande visuelle d'exploration, certification CE/FDA

---

## Contexte clinique

Le développement a intégré des observations cliniques au CHU Mohammed VI et à l'Hôpital Militaire Mohammed V (Rabat), incluant la chirurgie mini-invasive, la fluoroscopie et l'imagerie médicale.

---

*Projet PFA — UM6SS, 2025-2026*  
*Rapport complet disponible sur demande*
