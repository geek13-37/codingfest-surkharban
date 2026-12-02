"""Reusable UI drawing helpers."""

import pygame

from .assets import font_button
from .config import (
    PANEL, PANEL_LIGHT, BORDER, BORDER_LIGHT, GOLD, GOLD_LIGHT,
    FIRE, FIRE_LIGHT, RED, DANGER, TEXT, MUTED, GREEN, BLACKISH,
)


def clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))


def lighten(color, amount):
    return tuple(min(255, channel + amount) for channel in color)


def darken(color, amount):
    return tuple(max(0, channel - amount) for channel in color)


_ROUND_CACHE = {}


def rounded_surface(width, height, radius, fill, border=None, border_width=1):
    if width <= 0 or height <= 0:
        return pygame.Surface((1, 1), pygame.SRCALPHA)
    key = (width, height, radius, tuple(fill), tuple(border) if border else None, border_width)
    cached = _ROUND_CACHE.get(key)
    if cached is not None:
        return cached

    scale = 4
    temp = pygame.Surface((width * scale, height * scale), pygame.SRCALPHA)
    pygame.draw.rect(temp, fill, temp.get_rect(), border_radius=radius * scale)
    if border is not None and border_width > 0:
        pygame.draw.rect(
            temp, border, temp.get_rect(),
            width=border_width * scale, border_radius=radius * scale
        )
    cached = pygame.transform.smoothscale(temp, (width, height))
    _ROUND_CACHE[key] = cached
    return cached


def draw_round_rect(surface, rect, fill, radius=12, border=None, border_width=1):
    surface.blit(rounded_surface(rect.width, rect.height, radius, fill, border, border_width), rect.topleft)


def draw_panel(surface, rect, fill=PANEL, border=BORDER, radius=16, shadow=True):
    if shadow:
        shadow = rounded_surface(rect.width, rect.height, radius, (2, 7, 13, 70))
        surface.blit(shadow, rect.move(0, 5).topleft)
    draw_round_rect(surface, rect, fill, radius, border, 1)


def draw_button(surface, rect, text, base_color=PANEL_LIGHT, text_color=TEXT,
                font=font_button, border_color=BORDER_LIGHT, hover_accent=True,
                border_width=1):
    hover = rect.collidepoint(pygame.mouse.get_pos())
    color = lighten(base_color, 12) if hover else base_color
    draw_round_rect(surface, rect, color, 11, border_color, border_width)
    if hover:
        draw_round_rect(surface, rect, (255, 255, 255, 12), 11, GOLD_LIGHT, 1)
    label = font.render(text, True, text_color)
    surface.blit(label, label.get_rect(center=rect.center))


def draw_text(surface, text, font, color, center=None, topleft=None, shadow=False):
    image = font.render(text, True, color)
    rect = image.get_rect()
    if center is not None:
        rect.center = center
    elif topleft is not None:
        rect.topleft = topleft
    if shadow:
        shadow_image = font.render(text, True, BLACKISH)
        surface.blit(shadow_image, rect.move(2, 3))
    surface.blit(image, rect)
    return rect


def wrap_text(text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = word if not current else current + " " + word
        if font.size(candidate)[0] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped_text(surface, text, font, color, topleft, max_width, line_height=None):
    line_height = line_height or font.get_linesize()
    x, y = topleft
    for line in wrap_text(text, font, max_width):
        surface.blit(font.render(line, True, color), (x, y))
        y += line_height


def draw_arrow_icon(surface, center, color=GOLD_LIGHT, direction="right"):
    x, y = center
    if direction == "left":
        points = [(x + 9, y), (x - 7, y - 5), (x - 5, y), (x - 7, y + 5)]
    else:
        points = [(x - 9, y), (x + 7, y - 5), (x + 5, y), (x + 7, y + 5)]
    pygame.draw.polygon(surface, color, points)
    pygame.draw.line(surface, darken(color, 40), (x - 9, y), (x + 7, y), 1)


_SOUND_ICON_CACHE = {}


def _sound_icon_surface(icon_size, enabled, color, slash_color):
    """Иконка динамика рисуется в 4x и уменьшается, чтобы края были гладкими."""
    key = (icon_size, enabled, tuple(color), tuple(slash_color))
    cached = _SOUND_ICON_CACHE.get(key)
    if cached is not None:
        return cached

    supersample = 4
    n = icon_size * supersample
    surf = pygame.Surface((n, n), pygame.SRCALPHA)

    def point(fx, fy):
        return (int(fx * n), int(fy * n))

    def box(x0, y0, x1, y1):
        return pygame.Rect(
            int(x0 * n), int(y0 * n),
            max(1, int((x1 - x0) * n)), max(1, int((y1 - y0) * n))
        )

    # Корпус динамика и рупор.
    pygame.draw.rect(surf, color, box(0.26, 0.41, 0.40, 0.59))
    pygame.draw.polygon(surf, color, [
        point(0.40, 0.41), point(0.58, 0.25), point(0.58, 0.75), point(0.40, 0.59)
    ])

    if enabled:
        for radius in (0.16, 0.29):
            r = int(radius * n)
            circle = pygame.Rect(int(0.58 * n - r), int(0.50 * n - r), 2 * r, 2 * r)
            pygame.draw.arc(surf, color, circle, -0.95, 0.95, max(2, int(0.055 * n)))
    else:
        pygame.draw.line(surf, slash_color, point(0.60, 0.29), point(0.82, 0.71),
                         max(2, int(0.06 * n)))

    icon = pygame.transform.smoothscale(surf, (icon_size, icon_size))
    _SOUND_ICON_CACHE[key] = icon
    return icon


def draw_sound_icon(surface, rect, enabled, hover=False):
    draw_round_rect(surface, rect, PANEL_LIGHT if not hover else lighten(PANEL_LIGHT, 12),
                    9, BORDER_LIGHT, 1)
    color = TEXT if enabled else MUTED
    icon = _sound_icon_surface(24, enabled, color, DANGER)
    surface.blit(icon, icon.get_rect(center=rect.center))


def draw_check_icon(surface, center, color=GOLD_LIGHT):
    x, y = center
    pygame.draw.lines(surface, color, False, [(x - 6, y), (x - 1, y + 5), (x + 8, y - 7)], 2)


def draw_flame_icon(surface, center, size=10):
    x, y = center
    pygame.draw.polygon(surface, FIRE, [
        (x, y - size), (x + size * 0.7, y), (x + size, y + size * 0.7),
        (x, y + size), (x - size, y + size * 0.7), (x - size * 0.7, y)
    ])
    pygame.draw.polygon(surface, FIRE_LIGHT, [
        (x, y - size * 0.5), (x + size * 0.35, y + size * 0.3),
        (x, y + size * 0.7), (x - size * 0.35, y + size * 0.3)
    ])


def draw_progress_bar(surface, rect, ratio, color=GOLD):
    draw_round_rect(surface, rect, (12, 18, 30), 4, BORDER, 1)
    ratio = clamp(ratio, 0.0, 1.0)
    if ratio > 0:
        fill = pygame.Rect(rect.x, rect.y, int(rect.width * ratio), rect.height)
        draw_round_rect(surface, fill, color, 4)
