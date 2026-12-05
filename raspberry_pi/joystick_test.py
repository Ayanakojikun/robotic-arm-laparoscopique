"""Affiche en direct les axes et boutons de la manette, pour regler config.py."""
import time

import pygame


def main() -> None:
    pygame.init()
    pygame.joystick.init()
    if pygame.joystick.get_count() == 0:
        raise SystemExit("Aucune manette detectee.")
    js = pygame.joystick.Joystick(0)
    js.init()
    print(f"{js.get_name()} - Ctrl+C pour quitter")
    try:
        while True:
            pygame.event.pump()
            axes = " ".join(f"{i}:{js.get_axis(i):+.2f}" for i in range(js.get_numaxes()))
            buttons = [i for i in range(js.get_numbuttons()) if js.get_button(i)]
            print(f"\raxes {axes} | boutons {buttons}      ", end="", flush=True)
            time.sleep(0.05)
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
