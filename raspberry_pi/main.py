"""LapCamHolder - programme principal du Raspberry Pi.

Lit la manette PlayStation, applique le filtrage anti-derive et envoie les
consignes d'angle a l'Arduino par liaison serie.

Lancement :  python3 -m raspberry_pi.main            (depuis la racine du depot)
Simulation : python3 -m raspberry_pi.main --dry-run  (sans Arduino : affiche les trames)
"""
from __future__ import annotations

import argparse
import sys
import time

from . import config
from .controller_logic import (changed_joints, encode_home, encode_stepper,
                               encode_stop, home_angles, step_angles)


class DryRunSerial:
    """Remplace le port serie : affiche les trames au lieu de les envoyer."""

    def write(self, data: bytes) -> None:
        sys.stdout.write("-> " + data.decode("ascii"))

    def close(self) -> None:
        pass


def open_serial(dry_run: bool):
    if dry_run:
        return DryRunSerial()
    import serial  # pyserial
    link = serial.Serial(config.SERIAL_PORT, config.SERIAL_BAUD, timeout=0.1)
    time.sleep(2.0)  # l'Arduino Uno redemarre a l'ouverture du port
    return link


def open_joystick():
    import pygame
    pygame.init()
    pygame.joystick.init()
    if pygame.joystick.get_count() == 0:
        raise SystemExit("Aucune manette detectee. Branchez-la (USB ou Bluetooth) puis relancez.")
    js = pygame.joystick.Joystick(0)
    js.init()
    print(f"Manette : {js.get_name()} ({js.get_numaxes()} axes, {js.get_numbuttons()} boutons)")
    return pygame, js


def run(dry_run: bool = False) -> None:
    pygame, js = open_joystick()
    link = open_serial(dry_run)
    joints = config.JOINTS
    angles = home_angles(joints)
    link.write(encode_home())
    dt = 1.0 / config.LOOP_HZ
    print("Pret. Triangle = position de reference, Rond = arret, Options = quitter.")
    try:
        while True:
            t0 = time.monotonic()
            pygame.event.pump()

            if js.get_button(config.BUTTON_QUIT):
                break
            if js.get_button(config.BUTTON_STOP):
                link.write(encode_stop())
                time.sleep(0.3)
                continue
            if js.get_button(config.BUTTON_HOME):
                angles = home_angles(joints)
                link.write(encode_home())
                time.sleep(0.3)
                continue

            axes = [js.get_axis(i) for i in range(js.get_numaxes())]
            new_angles = step_angles(angles, axes, joints, config.DEADZONE,
                                     config.MAX_SPEED_DEG_S, dt)
            for frame in changed_joints(angles, new_angles, joints):
                link.write(frame)
            angles = new_angles

            if js.get_button(config.BUTTON_INSERT):
                link.write(encode_stepper(config.INSERTION_STEPS_PER_TICK))
            elif js.get_button(config.BUTTON_RETRACT):
                link.write(encode_stepper(-config.INSERTION_STEPS_PER_TICK))

            time.sleep(max(0.0, dt - (time.monotonic() - t0)))
    except KeyboardInterrupt:
        pass
    finally:
        link.write(encode_stop())
        link.close()
        pygame.quit()
        print("Arret propre.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pilotage du LapCamHolder par manette")
    parser.add_argument("--dry-run", action="store_true",
                        help="ne pas ouvrir le port serie, afficher les trames")
    run(parser.parse_args().dry_run)


if __name__ == "__main__":
    main()
