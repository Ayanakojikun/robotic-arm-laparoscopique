"""Logique pure du pilotage (sans materiel) : testable sur n'importe quel PC.

Chaine : axes manette -> zone morte -> variation d'angle -> butees -> trame serie.
Commande articulaire directe : aucune cinematique inverse.
"""
from __future__ import annotations


def apply_deadzone(value: float, deadzone: float) -> float:
    """Annule les petites valeurs (derive du joystick au repos).

    Au-dela du seuil, la valeur est re-echelonnee pour que la commande
    reparte de 0 juste apres la zone morte (pas de saut brusque).
    """
    if not -1.0 <= value <= 1.0:
        value = max(-1.0, min(1.0, value))
    if abs(value) < deadzone:
        return 0.0
    sign = 1.0 if value > 0 else -1.0
    return sign * (abs(value) - deadzone) / (1.0 - deadzone)


def clamp(angle: float, lo: float, hi: float) -> float:
    """Butee logicielle : limite l'angle a [lo, hi]."""
    return max(lo, min(hi, angle))


def step_angles(angles: list[float], axes: list[float], joints: list[dict],
                deadzone: float, max_speed_deg_s: float, dt: float) -> list[float]:
    """Calcule les nouveaux angles a partir de l'etat des axes.

    angles : angles courants (deg), un par articulation
    axes   : valeurs brutes des axes de la manette, entre -1 et 1
    """
    new = []
    for angle, joint in zip(angles, joints):
        raw = axes[joint["axis"]] if joint["axis"] < len(axes) else 0.0
        cmd = apply_deadzone(raw, deadzone)
        if joint.get("invert"):
            cmd = -cmd
        target = angle + cmd * max_speed_deg_s * dt
        new.append(clamp(target, joint["min"], joint["max"]))
    return new


def home_angles(joints: list[dict]) -> list[float]:
    """Positions de reference de toutes les articulations."""
    return [float(j["home"]) for j in joints]


# ---- Protocole serie (une commande par ligne, ASCII) ----
#   J,<canal>,<angle>   angle entier en degres pour un servomoteur
#   S,<pas>             pas relatifs du moteur d'insertion (+ inserer, - retirer)
#   H                   retour a la position de reference
#   X                   arret : plus aucun mouvement jusqu'a la commande suivante

def encode_joint(channel: int, angle: float) -> bytes:
    return f"J,{channel},{int(round(angle))}\n".encode("ascii")


def encode_stepper(steps: int) -> bytes:
    return f"S,{int(steps)}\n".encode("ascii")


def encode_home() -> bytes:
    return b"H\n"


def encode_stop() -> bytes:
    return b"X\n"


def changed_joints(previous: list[float], current: list[float],
                   joints: list[dict]) -> list[bytes]:
    """N'envoie que les articulations dont l'angle entier a change.

    Limite le trafic serie : au repos (zone morte), rien n'est envoye.
    """
    frames = []
    for old, new, joint in zip(previous, current, joints):
        if int(round(old)) != int(round(new)):
            frames.append(encode_joint(joint["channel"], new))
    return frames
