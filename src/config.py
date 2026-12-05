"""Game constants, palette, targets and difficulty presets."""

WIDTH, HEIGHT = 1000, 700
FPS = 60
GROUND_Y = HEIGHT - 100
WORLD_W = 2000
MAX_NAME_LEN = 18

SKY_TOP = (25, 32, 68)
SKY_MID = (138, 79, 125)
SKY_LOW = (232, 136, 114)
SUN = (255, 214, 102)
SUN_GLOW = (250, 174, 96)
HILL_FAR = (74, 59, 99)
HILL_NEAR = (52, 78, 65)
STEPPE = (88, 129, 87)
STEPPE_DARK = (58, 90, 64)
WOOD = (140, 82, 42)
WOOD_DARK = (78, 46, 22)
BOW_WOOD = (165, 103, 52)
GOLD = (224, 180, 112)
GOLD_LIGHT = (246, 218, 164)
FIRE = (238, 110, 64)
FIRE_LIGHT = (255, 190, 112)
RED = (200, 70, 74)
DANGER = (166, 76, 82)
TEXT = (236, 240, 246)
MUTED = (150, 163, 181)
PANEL = (17, 23, 36)
PANEL_LIGHT = (28, 36, 53)
BORDER = (62, 73, 96)
BORDER_LIGHT = (94, 108, 134)
SUR_LEATHER = (164, 113, 72)
SUR_RED = (205, 55, 55)
AIR_GOLD = (231, 177, 74)
AIR_RED = (200, 54, 54)
GREEN = (62, 138, 116)
SILVER = (190, 202, 212)
BRONZE = (196, 130, 76)
DEEL = (45, 83, 130)
DEEL_DARK = (29, 58, 94)
SASH = (190, 70, 55)
FUR = (226, 213, 190)
SKIN = (213, 166, 128)
BLACKISH = (6, 12, 22)

TARGET_DATA = {
    "near": {
        "name": "Ближний сур",
        "points": 50,
        "kind": "ground",
        "radius": 20,
        "base_x": 980,
        "base_y": GROUND_Y - 24,
        "speed": 1.0,
        "bob": 0,
        "desc": "Ближний рубеж",
    },
    "mid": {
        "name": "Средний сур",
        "points": 75,
        "kind": "ground",
        "radius": 20,
        "base_x": 1250,
        "base_y": GROUND_Y - 24,
        "speed": 1.0,
        "bob": 0,
        "desc": "Средняя дистанция",
    },
    "far": {
        "name": "Дальний сур",
        "points": 100,
        "kind": "ground",
        "radius": 20,
        "base_x": 1550,
        "base_y": GROUND_Y - 24,
        "speed": 1.0,
        "bob": 0,
        "hp": 2,
        "desc": "Бронированный рубеж",
    },
    "air": {
        "name": "Большой диск",
        "points": 170,
        "kind": "air",
        "radius": 22,
        "base_x": 1150,
        "base_y": 235,
        "speed": 3.0,
        "bob": 26,
        "desc": "Подвижный диск",
    },
    "air_small": {
        "name": "Малый диск",
        "points": 200,
        "kind": "air",
        "radius": 14,
        "base_x": 1400,
        "base_y": 205,
        "speed": 3.4,
        "bob": 34,
        "desc": "Быстрый маленький диск",
    },
    "gold": {
        "name": "Золотой сур",
        "points": 200,
        "kind": "gold",
        "radius": 17,
        "base_x": 1750,
        "base_y": GROUND_Y - 22,
        "speed": 2.6,
        "bob": 7,
        "desc": "Ходит по всему полю",
    },
}

TARGET_ORDER = ["near", "mid", "far", "air", "air_small", "gold"]

DIFFICULTIES = [
    {
        "name": "Новичок",
        "wind": 0.02,
        "speed": 0.85,
        "arrows": 30,
        "mult": 1.0,
        "target_keys": ["near", "mid", "far", "air"],
        "desc": "Спокойный ветер, медленные мишени",
    },
    {
        "name": "Охотник",
        "wind": 0.11,
        "speed": 1.1,
        "arrows": 26,
        "mult": 1.25,
        "target_keys": ["near", "mid", "far", "air", "gold"],
        "desc": "Средний ветер, подвижные мишени",
    },
    {
        "name": "Мастер",
        "wind": 0.2,
        "speed": 1.45,
        "arrows": 22,
        "mult": 1.5,
        "target_keys": ["near", "mid", "far", "air", "air_small", "gold"],
        "desc": "Сильный ветер и быстрые мишени",
    },
]
