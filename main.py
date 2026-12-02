"""Entry point for Surkharban: Огненная стрела."""

import sys

try:
    import pygame
    import pygame.font
    import pygame.mixer
except Exception as error:
    print("Pygame установлен без модулей mixer/font.")
    print("Поставьте pygame-ce - он работает на Python 3.14 и включает все нужное:")
    print()
    print("    python -m pip uninstall -y pygame")
    print("    python -m pip install pygame-ce")
    print()
    print(f"Причина: {error}")
    sys.exit(1)

from src.screen import screen, clock  # noqa: F401 - initializes Pygame first
from src.game import SurkharbanGame


def main():
    game = SurkharbanGame()
    game.run()


if __name__ == "__main__":
    main()
