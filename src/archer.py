"""Procedural Buryat archer and the bow model."""

import math
import pygame

from .assets import BOW_IMAGE
from .config import (
    GROUND_Y, BOW_WOOD, GOLD, GOLD_LIGHT, FIRE, FIRE_LIGHT,
    DEEL, DEEL_DARK, SASH, FUR, SKIN, TEXT,
)
from .ui import lighten, darken


def render_archer_sprite(aim_angle=-0.3, power=0.0, charging=False, fire=False, show_arrow=True):
    """Спрайт лучника 220x240, ноги на нижней границе."""
    surface = pygame.Surface((220, 240), pygame.SRCALPHA)
    body_x = 80
    feet_y = 230

    # Мягкая полупрозрачная тень на земле.
    shadow = pygame.Surface((100, 18), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (20, 45, 33, 95), shadow.get_rect())
    surface.blit(shadow, (body_x - 50, 222))

    # Ноги и сапоги - стоят на земле.
    pygame.draw.line(surface, DEEL_DARK, (body_x - 12, 188), (body_x - 16, 228), 10)
    pygame.draw.line(surface, DEEL_DARK, (body_x + 12, 188), (body_x + 16, 228), 10)
    pygame.draw.ellipse(surface, (53, 37, 28), (body_x - 30, 227, 24, 13))
    pygame.draw.ellipse(surface, (53, 37, 28), (body_x + 6, 227, 24, 13))

    # Длинный дээл.
    deel_points = [
        (body_x - 26, 125), (body_x + 26, 125), (body_x + 33, 188),
        (body_x + 20, 200), (body_x, 205), (body_x - 20, 200),
        (body_x - 33, 188),
    ]
    pygame.draw.polygon(surface, DEEL, deel_points)
    # Боковые тени и блик - дээл перестает быть плоским.
    pygame.draw.polygon(surface, DEEL_DARK, [
        (body_x + 4, 130), (body_x + 26, 125), (body_x + 33, 188),
        (body_x + 20, 200), (body_x + 7, 203)
    ])
    pygame.draw.polygon(surface, lighten(DEEL, 14), [
        (body_x - 24, 132), (body_x - 12, 127), (body_x - 8, 182), (body_x - 22, 193)
    ])
    pygame.draw.polygon(surface, darken(DEEL, 35), deel_points, 2)
    pygame.draw.line(surface, GOLD, (body_x, 130), (body_x, 202), 2)
    pygame.draw.line(surface, GOLD_LIGHT, (body_x - 30, 190), (body_x + 30, 190), 2)

    # Пояс-кушак и свисающие концы.
    pygame.draw.rect(surface, SASH, (body_x - 27, 168, 54, 11), border_radius=3)
    pygame.draw.rect(surface, darken(SASH, 35), (body_x - 27, 168, 54, 11), width=1, border_radius=3)
    pygame.draw.line(surface, GOLD_LIGHT, (body_x - 26, 173), (body_x + 26, 173), 1)
    pygame.draw.polygon(surface, SASH, [
        (body_x - 23, 177), (body_x - 31, 201), (body_x - 18, 196), (body_x - 13, 178)
    ])
    pygame.draw.polygon(surface, darken(SASH, 40), [
        (body_x - 23, 177), (body_x - 31, 201), (body_x - 18, 196), (body_x - 13, 178)
    ], 1)

    # Блики на сапогах.
    pygame.draw.line(surface, (93, 68, 49), (body_x - 24, 231), (body_x - 13, 231), 2)
    pygame.draw.line(surface, (93, 68, 49), (body_x + 12, 231), (body_x + 23, 231), 2)

    # Грудь и плечи.
    pygame.draw.ellipse(surface, lighten(DEEL, 12), (body_x - 27, 126, 54, 35))
    pygame.draw.arc(surface, GOLD, (body_x - 22, 133, 44, 22), 3.3, 6.0, 2)

    # Колчан за спиной.
    quiver = pygame.Rect(body_x - 48, 124, 18, 57)
    pygame.draw.rect(surface, (81, 48, 31), quiver, border_radius=5)
    pygame.draw.rect(surface, (48, 29, 20), quiver, width=2, border_radius=5)
    for index in range(3):
        ax = quiver.x + 4 + index * 4
        pygame.draw.line(surface, (220, 200, 170), (ax, quiver.y + 4), (ax - 3, quiver.y - 12), 2)
        pygame.draw.polygon(surface, (200, 75, 60),
                            [(ax - 3, quiver.y - 12), (ax + 2, quiver.y - 8), (ax - 2, quiver.y - 4)])

    # Шея.
    pygame.draw.rect(surface, SKIN, (body_x - 3, 104, 16, 24), border_radius=4)
    pygame.draw.line(surface, (188, 142, 108), (body_x - 2, 110), (body_x - 2, 124), 1)

    # Голова.
    pygame.draw.circle(surface, SKIN, (body_x + 3, 100), 15)
    pygame.draw.circle(surface, (67, 41, 28), (body_x + 3, 95), 15)
    pygame.draw.ellipse(surface, SKIN, (body_x - 6, 93, 20, 22))
    pygame.draw.circle(surface, (37, 27, 22), (body_x + 9, 100), 2)
    pygame.draw.line(surface, (78, 48, 34), (body_x - 2, 106), (body_x + 8, 106), 2)
    # Бровь, нос и легкая тень на щеке.
    pygame.draw.line(surface, (66, 42, 30), (body_x + 2, 96), (body_x + 10, 95), 1)
    pygame.draw.line(surface, (166, 115, 84), (body_x + 11, 101), (body_x + 8, 105), 1)
    pygame.draw.line(surface, (129, 82, 64), (body_x - 1, 108), (body_x + 6, 108), 1)

    # Шапка с меховой опушкой.
    pygame.draw.ellipse(surface, FUR, (body_x - 21, 82, 48, 13))
    pygame.draw.ellipse(surface, darken(FUR, 35), (body_x - 21, 82, 48, 13), 1)
    for offset_x in range(-16, 18, 7):
        pygame.draw.line(surface, darken(FUR, 45),
                         (body_x + offset_x, 83), (body_x + offset_x + 3, 93), 1)
    hat_points = [(body_x - 13, 84), (body_x + 17, 84), (body_x + 9, 62), (body_x - 5, 62)]
    pygame.draw.polygon(surface, DEEL_DARK, hat_points)
    pygame.draw.polygon(surface, GOLD, hat_points, 1)
    pygame.draw.line(surface, GOLD_LIGHT, (body_x - 10, 86), (body_x + 14, 86), 1)
    pygame.draw.circle(surface, SASH, (body_x + 2, 62), 4)

    # Лук и руки.
    bx, by = 150, 120
    pull = 20.0 * power if charging else 3.0
    tip_distance = 48
    top_tip = (
        bx + math.cos(aim_angle - 1.06) * tip_distance,
        by + math.sin(aim_angle - 1.06) * tip_distance,
    )
    bottom_tip = (
        bx + math.cos(aim_angle + 1.06) * tip_distance,
        by + math.sin(aim_angle + 1.06) * tip_distance,
    )
    grip = (bx + math.cos(aim_angle) * 17, by + math.sin(aim_angle) * 17)
    nock = (bx - math.cos(aim_angle) * pull, by - math.sin(aim_angle) * pull)

    # Руки с локтями.
    shoulder_bow = (body_x + 16, 132)
    elbow_bow = (
        shoulder_bow[0] + (grip[0] - shoulder_bow[0]) * 0.52,
        shoulder_bow[1] + (grip[1] - shoulder_bow[1]) * 0.52 + 7,
    )
    pygame.draw.lines(surface, DEEL, False, [shoulder_bow, elbow_bow, grip], 9)
    shoulder_draw = (body_x + 12, 138)
    elbow_draw = (
        shoulder_draw[0] + (nock[0] - shoulder_draw[0]) * 0.5,
        shoulder_draw[1] + (nock[1] - shoulder_draw[1]) * 0.5 + 6,
    )
    pygame.draw.lines(surface, lighten(DEEL, 10), False, [shoulder_draw, elbow_draw, nock], 7)
    pygame.draw.circle(surface, SKIN, (int(grip[0]), int(grip[1])), 5)
    pygame.draw.circle(surface, SKIN, (int(nock[0]), int(nock[1])), 5)

    # Плечи лука и тетива.
    if BOW_IMAGE is not None:
        bow_height = 100
        bow_width = max(10, int(BOW_IMAGE.get_width() * bow_height / BOW_IMAGE.get_height()))
        bow_sprite = pygame.transform.smoothscale(BOW_IMAGE, (bow_width, bow_height))
        bow_sprite = pygame.transform.flip(bow_sprite, True, False)
        # rotozoom поворачивает без обрезки краёв, поэтому концы лука не съезжают.
        bow_sprite = pygame.transform.rotozoom(bow_sprite, -math.degrees(aim_angle), 1.0)
        surface.blit(bow_sprite, bow_sprite.get_rect(center=(int(grip[0]), int(grip[1]))))
        string_axis = aim_angle - math.pi / 2
        # Тетива идёт от одного конца лука к другому, заканчиваясь на краешках.
        string_top = (
            grip[0] + math.cos(string_axis) * 49,
            grip[1] + math.sin(string_axis) * 49,
        )
        string_bottom = (
            grip[0] - math.cos(string_axis) * 49,
            grip[1] - math.sin(string_axis) * 49,
        )
    else:
        pygame.draw.lines(surface, BOW_WOOD, False, [top_tip, grip, bottom_tip], 6)
        pygame.draw.lines(surface, darken(BOW_WOOD, 40), False, [top_tip, grip, bottom_tip], 2)
        pygame.draw.circle(surface, GOLD, (int(top_tip[0]), int(top_tip[1])), 3)
        pygame.draw.circle(surface, GOLD, (int(bottom_tip[0]), int(bottom_tip[1])), 3)
        # Обмотка рукояти.
        wrap_perp = (math.cos(aim_angle + math.pi / 2), math.sin(aim_angle + math.pi / 2))
        for wrap_offset in (-5, 0, 5):
            start = (grip[0] + wrap_perp[0] * wrap_offset, grip[1] + wrap_perp[1] * wrap_offset)
            end = (start[0] + math.cos(aim_angle) * 5, start[1] + math.sin(aim_angle) * 5)
            pygame.draw.line(surface, GOLD_LIGHT, start, end, 1)
        string_top = top_tip
        string_bottom = bottom_tip
    pygame.draw.lines(surface, (238, 229, 205), False, [string_top, nock, string_bottom], 2)

    # Стрела на тетиве.
    if show_arrow:
        tip = (
            nock[0] + math.cos(aim_angle) * 62,
            nock[1] + math.sin(aim_angle) * 62,
        )
        pygame.draw.line(surface, GOLD_LIGHT, nock, tip, 3)
        pygame.draw.polygon(surface, (230, 228, 214), [
            (nock[0], nock[1]),
            (nock[0] - math.cos(aim_angle) * 11 - math.sin(aim_angle) * 4,
             nock[1] - math.sin(aim_angle) * 11 + math.cos(aim_angle) * 4),
            (nock[0] - math.cos(aim_angle) * 7,
             nock[1] - math.sin(aim_angle) * 7),
            (nock[0] - math.cos(aim_angle) * 11 + math.sin(aim_angle) * 4,
             nock[1] - math.sin(aim_angle) * 11 - math.cos(aim_angle) * 4),
        ])
        pygame.draw.circle(surface, GOLD, (int(tip[0]), int(tip[1])), 4)

        if fire:
            pygame.draw.circle(surface, FIRE, (int(tip[0]), int(tip[1])), 9)
            pygame.draw.circle(surface, FIRE_LIGHT, (int(tip[0]), int(tip[1])), 4)

    return surface


ARCHER_SCALE = 0.8
ARCHER_X = 120
BOW_POS = (ARCHER_X + 40 * ARCHER_SCALE, GROUND_Y - 120 * ARCHER_SCALE)


def draw_archer(surface, x, ground_y, aim_angle=-0.3, power=0.0, charging=False,
                fire=False, scale=1.0, offset=(0, 0), show_arrow=True, time_sec=0.0):
    sprite = render_archer_sprite(aim_angle, power, charging, fire, show_arrow)
    if abs(scale - 1.0) > 0.001:
        size = (max(1, int(sprite.get_width() * scale)), max(1, int(sprite.get_height() * scale)))
        sprite = pygame.transform.smoothscale(sprite, size)
    # Лучник стоит на земле, без покачивания.
    rect = sprite.get_rect(midbottom=(int(x + offset[0]), int(ground_y + offset[1])))
    surface.blit(sprite, rect)
