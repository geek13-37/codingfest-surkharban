"""Fonts and external image assets."""

import os
import pygame

from .paths import resource_path


def load_font(size, bold=False):
    local_font = resource_path("assets", "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    if os.path.exists(local_font):
        try:
            return pygame.font.Font(local_font, size)
        except pygame.error:
            pass
    for family in ("dejavusans", "liberationsans", "notosans", "arial"):
        path = pygame.font.match_font(family, bold=bold)
        if path:
            try:
                return pygame.font.Font(path, size)
            except pygame.error:
                continue
    return pygame.font.Font(None, size)


font_title = load_font(40, True)
font_h1 = load_font(27, True)
font_sub = load_font(19, True)
font_button = load_font(18)
font_text = load_font(16)
font_small = load_font(14)
font_tiny = load_font(12)


def load_image(*parts):
    path = resource_path(*parts)
    if os.path.exists(path):
        try:
            return pygame.image.load(path).convert_alpha()
        except pygame.error:
            pass
    return None


def load_asset(name):
    for extension in (".png", ".webp", ".jpg", ".jpeg"):
        image = load_image("assets", name + extension)
        if image is not None:
            return image
    return None


BOW_IMAGE = load_asset("buryat_bow_cut") or load_asset("buryat_bow")
SUR_IMAGE = load_asset("sur_target_cut") or load_asset("sur_target")
AIR_IMAGE = load_asset("air_target_cut") or load_asset("air_target")
YURT_IMAGE = load_asset("yurt_cut") or load_asset("yurt")
