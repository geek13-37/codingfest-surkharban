"""Pygame initialization, main window and clock."""

import pygame

from .config import WIDTH, HEIGHT


try:
    pygame.mixer.pre_init(44100, -16, 1, 512)
except Exception:
    # Если на машине нет аудиоустройства, игра все равно должна запуститься.
    pass

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Сурхарбан: Огненная стрела - Бурятская стрельба из лука")
clock = pygame.time.Clock()


def _make_window_icon():
    """Пиктограмма окна: традиционный лук со стрелой."""
    icon = pygame.Surface((32, 32), pygame.SRCALPHA)
    wood = (165, 103, 52)
    dark = (120, 72, 34)
    string = (238, 234, 220)
    gold = (224, 180, 112)
    # Плечи лука.
    pygame.draw.arc(icon, wood, (6, 2, 20, 28), -1.45, 1.45, 4)
    pygame.draw.arc(icon, dark, (8, 4, 16, 24), -1.4, 1.4, 2)
    # Тетива.
    pygame.draw.line(icon, string, (9, 7), (9, 25), 2)
    # Стрела на тетиве.
    pygame.draw.line(icon, gold, (12, 5), (12, 26), 2)
    pygame.draw.polygon(icon, (200, 70, 74), [(12, 1), (9, 7), (12, 5), (15, 7)])
    return icon


try:
    pygame.display.set_icon(_make_window_icon())
except pygame.error:
    pass
