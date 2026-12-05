"""Configuration du LapCamHolder (Raspberry Pi).

Toutes les valeurs reglables sont ici : port serie, zone morte, vitesses,
limites articulaires et correspondance manette -> articulations.
Les numeros d'axes/boutons correspondent a une manette PS4/PS5 lue par
pygame sous Linux ; verifiez-les avec `python3 -m raspberry_pi.joystick_test`.
"""

# Liaison serie vers l'Arduino Uno
SERIAL_PORT = "/dev/ttyACM0"
SERIAL_BAUD = 115200

# Filtrage anti-derive : en dessous de ce seuil, l'axe est considere au repos
DEADZONE = 0.15

# Frequence de la boucle lecture -> traitement -> envoi (Hz)
LOOP_HZ = 50

# Vitesse maximale d'une articulation, en degres par seconde (axe a fond)
MAX_SPEED_DEG_S = 45.0

# Pas du moteur d'insertion envoyes par appui (28BYJ-48, demi-pas)
INSERTION_STEPS_PER_TICK = 8

# Articulations pilotees par la PCA9685.
# channel : canal PCA9685 ; home : position de reference (deg) ;
# min/max : butees logicielles (deg) ; axis : axe manette ; invert : sens
JOINTS = [
    {"name": "epaule",          "channel": 0, "home": 90, "min": 30, "max": 150, "axis": 1, "invert": True},
    {"name": "coude",           "channel": 1, "home": 90, "min": 20, "max": 160, "axis": 4, "invert": True},
    {"name": "poignet_haut_bas", "channel": 2, "home": 90, "min": 10, "max": 170, "axis": 3, "invert": False},
    {"name": "poignet_gauche_droite", "channel": 3, "home": 90, "min": 10, "max": 170, "axis": 0, "invert": False},
]

# Boutons (manette PS4/PS5 sous pygame / Linux)
BUTTON_INSERT = 5      # R1 : inserer l'endoscope
BUTTON_RETRACT = 4     # L1 : retirer l'endoscope
BUTTON_HOME = 3        # Triangle : retour a la position de reference
BUTTON_STOP = 1        # Rond : arret (le bras garde sa position)
BUTTON_QUIT = 9        # Options : quitter le programme
