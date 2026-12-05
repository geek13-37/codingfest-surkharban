"""Targets, particles and floating score text."""

import math
import random
import pygame

from .assets import font_small
from .config import (
    TARGET_DATA, WIDTH, GROUND_Y, SUR_LEATHER, SUR_RED,
    AIR_GOLD, AIR_RED, GOLD, GOLD_LIGHT, TEXT,
)
from .ui import clamp, lighten, darken


class TargetSur:
    def __init__(self, key, speed_mult=1.0):
        data = TARGET_DATA[key]
        self.key = key
        self.name = data["name"]
        self.points = data["points"]
        self.kind = data["kind"]
        self.radius = data["radius"]
        self.base_x = float(data["base_x"])
        self.base_y = float(data["base_y"])
        self.x = self.base_x
        self.y = self.base_y
        self.alive = True
        self.phase = random.uniform(0.0, math.tau)
        self.dir = random.choice([-1, 1])
        self.speed = float(data.get("speed", 1.0)) * speed_mult
        self.bob = data.get("bob", 0)
        self.max_hp = int(data.get("hp", 1))
        self.hp = self.max_hp
        self.time = 0.0

    def update(self, dt):
        self.time += dt
        if self.kind == "air":
            self.x += self.speed * 60.0 * self.dir * dt
            left_limit, right_limit = self.base_x - 60, self.base_x + 60
            self.y = self.base_y + math.sin(self.time * 2.2 + self.phase) * self.bob
        elif self.kind == "gold":
            # Золотой сур проходит через соседние суры и возвращается обратно.
            self.x += self.speed * 60.0 * self.dir * dt
            left_limit, right_limit = self.base_x - 130, self.base_x + 130
            self.y = self.base_y + math.sin(self.time * 2.2 + self.phase) * self.bob
        else:
            # Наземные суры медленно ходят влево-вправо вокруг своего места.
            self.x += self.speed * 40.0 * self.dir * dt
            left_limit, right_limit = self.base_x - 22, self.base_x + 22
            self.y = self.base_y
        if self.x > right_limit:
            self.x = right_limit
            self.dir = -1
        elif self.x < left_limit:
            self.x = left_limit
            self.dir = 1

    def contains_point(self, px, py):
        return math.hypot(px - self.x, py - self.y) <= self.radius + 7

    def segment_hit(self, x1, y1, x2, y2):
        radius = self.radius + 6
        dx = x2 - x1
        dy = y2 - y1
        length_sq = dx * dx + dy * dy
        if length_sq <= 0.0001:
            return math.hypot(x1 - self.x, y1 - self.y) <= radius
        t = ((self.x - x1) * dx + (self.y - y1) * dy) / length_sq
        t = clamp(t, 0.0, 1.0)
        nearest_x = x1 + dx * t
        nearest_y = y1 + dy * t
        return math.hypot(nearest_x - self.x, nearest_y - self.y) <= radius


class Particle:
    def __init__(self, x, y, color, speed=140, size=4, life=0.7, gravity=220):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-speed, speed)
        self.vy = random.uniform(-speed, speed * 0.2)
        self.gravity = gravity
        self.size = random.randint(max(1, size - 2), size + 2)
        self.life = random.uniform(life * 0.6, life)
        self.max_life = self.life

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.life -= dt

    def draw(self, surface, offset):
        if self.life <= 0:
            return
        ratio = max(0.0, self.life / self.max_life)
        radius = max(1, int(self.size * ratio))
        pygame.draw.circle(
            surface, self.color,
            (int(self.x + offset[0]), int(self.y + offset[1])), radius
        )


class FloatingText:
    def __init__(self, text, x, y, color, life=1.2):
        self.text = text
        self.x = x
        self.y = y
        self.color = color
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.y -= 38 * dt
        self.life -= dt

    def draw(self, surface, offset, font):
        if self.life <= 0:
            return
        image = font.render(self.text, True, self.color)
        image.set_alpha(int(255 * clamp(self.life / self.max_life, 0.0, 1.0)))
        surface.blit(image, image.get_rect(center=(int(self.x + offset[0]), int(self.y + offset[1]))))


def draw_target(surface, target, offset=(0, 0)):
    if not target.alive:
        return
    x = int(target.x + offset[0])
    y = int(target.y + offset[1])

    if target.kind == "air":
        radius = target.radius
        pygame.draw.line(surface, (235, 226, 205), (x, 0), (x, y - radius), 1)
        pygame.draw.circle(surface, (52, 34, 28), (x + 4, y + 5), radius + 4)
        pygame.draw.circle(surface, AIR_GOLD, (x, y), radius)
        pygame.draw.circle(surface, AIR_RED, (x, y), max(2, int(radius * 0.7)))
        pygame.draw.circle(surface, TEXT, (x, y), max(1, int(radius * 0.36)))
        pygame.draw.circle(surface, AIR_RED, (x, y), max(2, int(radius * 0.18)))
        pygame.draw.circle(surface, (250, 238, 205), (x, y), radius, 2)
    else:
        width = 36 if target.kind == "ground" else 32
        height = 48 if target.kind == "ground" else 42
        rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        body_color = SUR_LEATHER if target.kind == "ground" else GOLD
        band_color = SUR_RED if target.kind == "ground" else (170, 50, 45)
        pygame.draw.ellipse(surface, (40, 64, 43), (rect.left + 3, rect.bottom - 4, width, 9))
        pygame.draw.rect(surface, darken(body_color, 45), rect, border_radius=10)
        inner = rect.inflate(-6, -6)
        pygame.draw.rect(surface, body_color, inner, border_radius=9)
        pygame.draw.rect(surface, band_color, (rect.left + 2, y - 5, width - 4, 12), border_radius=4)
        pygame.draw.line(surface, GOLD_LIGHT, (rect.left + 4, y + 7), (rect.right - 4, y + 7), 2)
        pygame.draw.line(surface, GOLD_LIGHT, (rect.left + 4, y - 15), (rect.right - 4, y - 15), 1)
        pygame.draw.ellipse(surface, lighten(body_color, 20), (rect.left + 5, rect.top + 3, width - 10, 9))
        pygame.draw.rect(surface, darken(body_color, 60), rect, width=2, border_radius=10)
        if target.kind == "gold":
            pygame.draw.circle(surface, (255, 244, 190), (x, y - 1), 4)

        if target.max_hp > 1:
            # Бронированные пластины по бокам.
            pygame.draw.rect(surface, (150, 160, 172), (rect.left - 1, y - 17, 6, 34), border_radius=2)
            pygame.draw.rect(surface, (150, 160, 172), (rect.right - 5, y - 17, 6, 34), border_radius=2)
            pygame.draw.circle(surface, (205, 212, 222), (rect.left + 2, y - 13), 2)
            pygame.draw.circle(surface, (205, 212, 222), (rect.right - 2, y - 13), 2)
        if target.hp < target.max_hp:
            # Трещины после скола.
            for cx0, cy0, cx1, cy1 in [
                (x - 7, y - 14, x - 2, y - 3),
                (x - 2, y - 3, x - 8, y + 8),
                (x + 6, y - 11, x + 2, y + 1),
                (x + 2, y + 1, x + 9, y + 11),
            ]:
                pygame.draw.line(surface, (38, 28, 22), (cx0, cy0), (cx1, cy1), 1)

    label = font_small.render(f"{target.points}", True, GOLD_LIGHT)
    surface.blit(label, label.get_rect(center=(x, y - target.radius - 24)))


def draw_target_icon(surface, key, center, size=56):
    data = TARGET_DATA[key]
    x, y = center
    if data["kind"] == "air":
        radius = max(3, size // 2)
        pygame.draw.circle(surface, AIR_GOLD, (x, y), radius)
        pygame.draw.circle(surface, AIR_RED, (x, y), max(2, int(radius * 0.62)))
        pygame.draw.circle(surface, TEXT, (x, y), max(1, int(radius * 0.34)))
        pygame.draw.circle(surface, AIR_RED, (x, y), max(1, int(radius * 0.16)))
    else:
        width = int(size * 0.55)
        height = int(size * 0.82)
        rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        body = SUR_LEATHER if data["kind"] == "ground" else GOLD
        pygame.draw.rect(surface, darken(body, 45), rect, border_radius=7)
        pygame.draw.rect(surface, body, rect.inflate(-4, -4), border_radius=6)
        pygame.draw.rect(surface, SUR_RED if data["kind"] == "ground" else (170, 50, 45),
                         (rect.left + 2, y - 3, width - 4, 7), border_radius=3)
        pygame.draw.rect(surface, darken(body, 60), rect, width=1, border_radius=7)
        if data.get("hp", 1) > 1:
            # Бронированный сур: металлические пластины по бокам.
            pygame.draw.rect(surface, (150, 160, 172), (rect.left - 1, y - 8, 4, 16), border_radius=2)
            pygame.draw.rect(surface, (150, 160, 172), (rect.right - 3, y - 8, 4, 16), border_radius=2)
            pygame.draw.circle(surface, (205, 212, 222), (rect.left + 1, y - 5), 1)
            pygame.draw.circle(surface, (205, 212, 222), (rect.right - 1, y - 5), 1)
