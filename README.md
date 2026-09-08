# Bras Robotique Porte-Laparoscopes

**Projet de Fin d'Année — Génie Biomédical, UM6SS (Rabat)**  
Un bras robotique à 6 degrés de liberté pour l'assistance chirurgicale laparoscopique, contrôlé via une manette PlayStation 4/5.

---

## Contexte

Ce projet vise à développer un bras robotique d'assistance chirurgicale destiné aux interventions laparoscopiques. Le système permet un positionnement précis des instruments chirurgicaux sous contrôle d'un opérateur via une manette sans fil, avec une interface de contrôle intuitive.

---

## Architecture du système

### Électronique

| Composant | Rôle |
|-----------|------|
| **Raspberry Pi 4** | Calcul principal, logique de contrôle, communication |
| **Arduino Uno** | Pilotage des drivers moteurs en temps réel |
| **Driver PWM PCA9685** | Contrôle de 6 canaux PWM pour les moteurs |
| **Moteurs NEMA 17** | Actionnement des 6 articulations du bras |
| **Manette PS4/PS5** | Interface homme-machine sans fil |
| **Communication série** | Liaison Raspberry Pi ↔ Arduino |

### Logiciel

| Couche | Technologies |
|----------|-------------|
| **Contrôle moteurs** | Python (Raspberry Pi), C++ (Arduino) |
| **Interface manette** | Bibliothèque pygame pour capture des entrées PS4/PS5 |
| **Logique de commande** | Algorithme de mapping joystick → angles moteurs |
| **Communication** | Protocole série UART (pyserial) |
| **Visualisation 3D** | [Three.js](https://threejs.org) pour simulation du bras |

### Mécanique

- **Design CAO** : SolidWorks (fichiers `.SLDPRT` / `.SLDASM`)
- **6 degrés de liberté** : base, épaule, coude, avant-bras, poignet, pince
- **Structure** : alliage d'aluminium et pièces imprimées en 3D

---

## Fonctionnalités

- Contrôle en temps réel via manette sans fil
- Mapping personnalisable des axes du joystick aux articulations
- Sécurités logicielles (limites angulaires, vitesse maximale)
- Interface de calibration des offsets moteurs
- Mode manuel et mode programmé (trajectoires prédéfinies)

---

## Compétences mobilisées

- Electronique embarquée (Raspberry Pi, Arduino, PCA9685)
- Communication série et protocole UART
- Développement Python pour le contrôle temps réel
- Conception CAO mécanique (SolidWorks)
- Imagerie médicale et robotique chirurgicale

---

## Fichiers

Les fichiers CAO SolidWorks (`.SLDPRT`, `.SLDASM`) et les schémas électroniques sont disponibles sur demande.

---

## Contexte clinique

Le développement de ce projet a été enrichi par une observation de 2 mois au CHU Mohammed VI et à l'Hôpital Militaire Mohammed V (Rabat), où j'ai eu l'accès aux équipements de chirurgie mini-invasive, fluoroscopie et imagerie interventionnelle — un environnement directement lié aux applications de la robotique chirurgicale.

---

*Projet académique — UM6SS, 2025-2026*
