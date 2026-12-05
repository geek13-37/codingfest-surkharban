"""Main game state machine and rendering."""

import math
import random
import sys
import pygame

from .screen import screen, clock
from .config import *
from .assets import (
    font_title, font_h1, font_sub, font_button, font_text, font_small, font_tiny,
)
from .audio import (
    SND_SHOOT, SND_HIT, SND_BULLSEYE, SND_FIRE, SND_MISS,
    SND_CLICK, SND_WIN, SND_LOSE, SND_ERROR, SND_WHOOSH, play_snd,
)
from .storage import get_best_score, save_record, sorted_records, clear_all_records
from .ui import (
    clamp, lighten, draw_round_rect, draw_panel, draw_button, draw_text,
    wrap_text, draw_wrapped_text, draw_arrow_icon, draw_sound_icon,
    draw_check_icon, draw_flame_icon,
)
from .entities import TargetSur, Particle, FloatingText, draw_target, draw_target_icon
from .archer import draw_archer, ARCHER_X, ARCHER_SCALE, BOW_POS


class SurkharbanGame:
    def __init__(self):
        self.state = "MENU"
        self.player_name = ""
        self.sound_enabled = True
        self.name_error = ""
        self.error_message = ""
        self.error_timer = 0.0

        self.diff_idx = 1
        self.total_arrows = 26

        self.score = 0
        self.arrows_left = 26
        self.streak = 0
        self.best_streak = 0
        self.round_num = 1
        self.shots_fired = 0
        self.hits = 0
        self.rounds_cleared = 0
        self.wind = 0.0
        self.wind_target = 0.0
        self.wind_timer = 0.0
        self.gust_timer = 0.0
        self.anim_time = 0.0
        self.shake_timer = 0.0
        self.round_banner_timer = 0.0

        self.aim_angle = -0.35
        self.charging = False
        self.power = 0.0
        self.arrow_active = False
        self.arrow_x = 0.0
        self.arrow_y = 0.0
        self.arrow_vx = 0.0
        self.arrow_vy = 0.0
        self.arrow_trail = []
        self.is_fire_arrow = False

        self.cam_x = 0.0
        self.cam_target = 0.0
        self.cam_hold = 0.0
        self.preview_timer = 0.0

        self.targets = []
        self.particles = []
        self.float_texts = []
        self.grass = [
            [random.uniform(0, WIDTH), random.uniform(GROUND_Y - 10, HEIGHT), random.uniform(0, math.tau)]
            for _ in range(38)
        ]
        self.wind_streaks = [
            [random.uniform(0, WIDTH), random.uniform(90, GROUND_Y - 70),
             random.uniform(26, 58), random.uniform(0.6, 1.4)]
            for _ in range(22)
        ]
        self.birds = [
            {"x": random.uniform(0, WIDTH), "y": random.uniform(90, 300),
             "vx": random.choice([-1, 1]) * random.uniform(18, 55),
             "phase": random.uniform(0, math.tau)}
            for _ in range(6)
        ]

        self.records_sort = "name"
        self.records_search = ""
        self.records_search_active = False
        self.records_scroll = 0
        self.confirm_clear = False

        self.end_reason = ""
        self.new_record = False
        self.best_score = 0

        self.build_background()

        # Главное меню.
        left = (WIDTH - 400) // 2
        top = 228
        button_width = 400
        button_height = 56
        gap = 12
        self.btn_play = pygame.Rect(left, top, button_width, button_height)
        self.btn_diff = pygame.Rect(left, top + (button_height + gap), button_width, button_height)
        self.btn_rules = pygame.Rect(left, top + 2 * (button_height + gap), button_width, button_height)
        self.btn_records = pygame.Rect(left, top + 3 * (button_height + gap), button_width, button_height)
        self.btn_quit = pygame.Rect(left, top + 4 * (button_height + gap), button_width, button_height)
        self.btn_sound_icon = pygame.Rect(WIDTH - 62, 20, 38, 38)

        self.btn_back = pygame.Rect(WIDTH // 2 - 130, 560, 260, 44)
        self.btn_rules_prev = pygame.Rect(160, 506, 180, 44)
        self.btn_rules_next = pygame.Rect(660, 506, 180, 44)
        self.btn_rules_back = pygame.Rect(280, 574, 200, 44)
        self.btn_rules_about = pygame.Rect(500, 574, 220, 44)
        self.btn_pause = pygame.Rect(WIDTH - 56, 18, 36, 34)
        self.about_back_state = "RULES"
        self.rules_page = 0

        # Сложность.
        self.btn_preset_easy = pygame.Rect(300, 208, 400, 56)
        self.btn_preset_normal = pygame.Rect(300, 274, 400, 56)
        self.btn_preset_hard = pygame.Rect(300, 340, 400, 56)
        self.btn_diff_back = pygame.Rect(350, 516, 300, 44)

        # Рекорды.
        self.btn_sort_name = pygame.Rect(110, 108, 200, 42)
        self.btn_sort_score = pygame.Rect(324, 108, 200, 42)
        self.search_rect = pygame.Rect(548, 108, 342, 42)
        self.btn_rec_back = pygame.Rect(110, 578, 220, 44)
        self.btn_rec_clear = pygame.Rect(690, 578, 200, 44)

        # Регистрация.
        self.input_rect = pygame.Rect(WIDTH // 2 - 190, 296, 380, 52)

        # Пауза.
        self.btn_resume = pygame.Rect(350, 330, 300, 48)
        self.btn_pause_menu = pygame.Rect(350, 392, 300, 48)

        # Окончание.
        self.btn_again = pygame.Rect(155, 476, 210, 48)
        self.btn_records_over = pygame.Rect(395, 476, 210, 48)
        self.btn_menu_over = pygame.Rect(635, 476, 210, 48)

    # ------------------------------------------------------------------
    # Настройки
    # ------------------------------------------------------------------

    def current_diff(self):
        return DIFFICULTIES[self.diff_idx]

    def get_score_multiplier(self):
        return self.current_diff()["mult"]

    def get_wind_max(self):
        return self.current_diff()["wind"]

    def get_speed_mult(self):
        return self.current_diff()["speed"]

    def current_preset_name(self):
        return self.current_diff()["name"]

    def apply_preset(self, preset):
        if preset == "easy":
            self.diff_idx = 0
        elif preset == "normal":
            self.diff_idx = 1
        else:
            self.diff_idx = 2
        play_snd(SND_CLICK, self.sound_enabled)

    # ------------------------------------------------------------------
    # Фон
    # ------------------------------------------------------------------

    def build_background(self):
        """Строит фон слоями для параллакса: небо, дальние сопки, ближние холмы, земля."""
        gy = GROUND_Y
        # Небо (статичное): градиент + солнце + птицы.
        sky = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            if y <= gy:
                ratio = y / max(1, gy)
                if ratio < 0.52:
                    t = ratio / 0.52
                    color = tuple(int(SKY_TOP[c] + (SKY_MID[c] - SKY_TOP[c]) * t) for c in range(3))
                else:
                    t = (ratio - 0.52) / 0.48
                    color = tuple(int(SKY_MID[c] + (SKY_LOW[c] - SKY_MID[c]) * t) for c in range(3))
            else:
                color = STEPPE
            pygame.draw.line(sky, color, (0, y), (WIDTH, y))
        sun_center = (780, 150)
        for radius, glow_color in [(86, (247, 150, 95)), (68, (252, 178, 105)), (54, SUN)]:
            glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*glow_color, 55), sun_center, radius)
            sky.blit(glow, (0, 0))
        pygame.draw.circle(sky, SUN, sun_center, 52)
        self.sky_surface = sky

        # Дальние сопки (двигаются медленно).
        far = pygame.Surface((WORLD_W, HEIGHT), pygame.SRCALPHA)
        far_pts = [(0, gy), (0, 360), (180, 300), (400, 378), (650, 282), (900, 352),
                   (1150, 292), (1400, 366), (1650, 300), (1900, 346), (WORLD_W, 322), (WORLD_W, gy)]
        pygame.draw.polygon(far, HILL_FAR, far_pts)
        self.far_hills = far

        # Ближние холмы (двигаются быстрее).
        near = pygame.Surface((WORLD_W, HEIGHT), pygame.SRCALPHA)
        near_pts = [(0, gy), (0, 458), (250, 395), (520, 478), (800, 382), (1080, 468),
                    (1350, 392), (1650, 462), (1900, 402), (WORLD_W, 446), (WORLD_W, gy)]
        pygame.draw.polygon(near, HILL_NEAR, near_pts)
        self.near_hills = near

        # Земля, трава и юрты (двигаются вместе с миром).
        ground = pygame.Surface((WORLD_W, HEIGHT), pygame.SRCALPHA)
        for y in range(gy, HEIGHT):
            t = (y - gy) / max(1, HEIGHT - gy)
            color = tuple(int(STEPPE[c] + (STEPPE_DARK[c] - STEPPE[c]) * t) for c in range(3))
            pygame.draw.line(ground, color, (0, y), (WORLD_W, y))
        pygame.draw.line(ground, GOLD, (0, gy), (WORLD_W, gy), 3)
        for index in range(WORLD_W // 8):
            x = index * 8 + 4
            pygame.draw.line(ground, (58, 98, 62), (x, gy + 2), (x, gy - 9), 2)
            pygame.draw.line(ground, (76, 120, 76), (x + 3, gy + 2), (x + 6, gy - 6), 1)
            pygame.draw.line(ground, (50, 86, 58), (x - 3, gy + 2), (x - 5, gy - 4), 1)
        for yurt_x in (600, 1250, 1850):
            self._draw_yurt(ground, yurt_x)
        self.ground_surface = ground

    def _draw_yurt(self, surface, yurt_x):
        yurt_y = GROUND_Y - 4
        wall = pygame.Rect(yurt_x - 34, yurt_y - 40, 68, 36)
        pygame.draw.rect(surface, (128, 96, 66), wall, border_radius=6)
        pygame.draw.rect(surface, (82, 60, 40), wall, width=2, border_radius=6)
        for sx in range(-24, 25, 8):
            pygame.draw.line(surface, (98, 72, 50), (yurt_x + sx, wall.top + 3), (yurt_x + sx, wall.bottom - 3), 1)
        pygame.draw.line(surface, (160, 118, 72), (wall.left, yurt_y - 16), (wall.right, yurt_y - 16), 2)
        pygame.draw.polygon(surface, (158, 124, 82), [
            (yurt_x - 46, yurt_y - 36), (yurt_x + 46, yurt_y - 36), (yurt_x, yurt_y - 76)
        ])
        pygame.draw.polygon(surface, (92, 66, 42), [
            (yurt_x - 46, yurt_y - 36), (yurt_x + 46, yurt_y - 36), (yurt_x, yurt_y - 76)
        ], 2)
        pygame.draw.ellipse(surface, (196, 158, 104), (yurt_x - 8, yurt_y - 80, 16, 6))
        pygame.draw.ellipse(surface, (92, 66, 42), (yurt_x - 8, yurt_y - 80, 16, 6), 1)
        pygame.draw.rect(surface, (66, 44, 30), (yurt_x - 10, yurt_y - 28, 20, 26), border_radius=3)
        pygame.draw.rect(surface, (120, 84, 52), (yurt_x - 10, yurt_y - 28, 20, 26), 2, border_radius=3)

    # ------------------------------------------------------------------
    # Данные и запуск
    # ------------------------------------------------------------------

    def reset_session(self):
        self.score = 0
        self.total_arrows = self.current_diff()["arrows"]
        self.arrows_left = self.total_arrows
        self.streak = 0
        self.best_streak = 0
        self.round_num = 1
        self.shots_fired = 0
        self.hits = 0
        self.rounds_cleared = 0
        self.wind = 0.0
        self.wind_target = 0.0
        self.wind_timer = 2.0
        self.gust_timer = random.uniform(3.5, 6.0)
        self.shake_timer = 0.0
        self.round_banner_timer = 1.5
        self.aim_angle = -0.35
        self.charging = False
        self.power = 0.0
        self.arrow_active = False
        self.cam_x = 0.0
        self.cam_target = 0.0
        self.cam_hold = 0.0
        self.preview_timer = 0.0
        self.arrow_trail.clear()
        self.is_fire_arrow = False
        self.particles.clear()
        self.float_texts.clear()
        self.end_reason = ""
        self.new_record = False
        self.best_score = 0
        self.spawn_targets()
        self.roll_wind(initial=True)

    def start_game(self):
        self.reset_session()
        self.state = "PLAYING"

    def finish_game(self, reason):
        if self.state != "PLAYING":
            return
        self.end_reason = reason
        self.new_record, save_error = save_record(self.player_name, self.score)
        if save_error:
            self.notify_error(save_error)
        self.best_score = get_best_score(self.player_name)
        self.state = "GAME_OVER"
        play_snd(SND_WIN if self.accuracy() >= 60 else SND_LOSE, self.sound_enabled)

    def notify_error(self, text):
        """Показывает сообщение об ошибке внизу справа вместо вылета."""
        try:
            self.error_message = str(text)
            self.error_timer = 6.0
        except Exception:
            pass

    def accuracy(self):
        if self.shots_fired <= 0:
            return 0.0
        return self.hits * 100.0 / self.shots_fired

    def toggle_sound(self):
        self.sound_enabled = not self.sound_enabled
        if self.sound_enabled:
            play_snd(SND_CLICK, True)

    def quit_game(self):
        if self.state in ("PLAYING", "PAUSED") and self.player_name and self.score > 0:
            save_record(self.player_name, self.score)
        pygame.quit()
        sys.exit()

    # ------------------------------------------------------------------
    # Мишени и ветер
    # ------------------------------------------------------------------

    def spawn_targets(self):
        speed_mult = self.get_speed_mult() * (1.0 + 0.06 * max(0, self.round_num - 1))
        keys = list(self.current_diff()["target_keys"])
        self.targets = [TargetSur(key, speed_mult) for key in keys]
        # Короткий показ мишеней в начале захода.
        self.preview_timer = 1.6
        self.cam_hold = 0.0

    def roll_wind(self, initial=False):
        max_wind = self.get_wind_max()
        if max_wind <= 0:
            self.wind_target = 0.0
            self.wind = 0.0
        else:
            self.wind_target = random.uniform(-max_wind, max_wind)
            if initial:
                self.wind = self.wind_target
            self.wind_timer = random.uniform(3.5, 5.5)

    def update_wind(self, dt):
        max_wind = self.get_wind_max()
        if max_wind <= 0:
            self.wind = 0.0
            return
        self.wind_timer -= dt
        if self.wind_timer <= 0:
            self.roll_wind()
        # Резкие порывы: ветер на пару секунд усиливается вдвое.
        self.gust_timer -= dt
        if self.gust_timer <= 0:
            self.gust_timer = random.uniform(3.5, 6.5)
            self.wind_target = random.choice([-1, 1]) * max_wind * 2.0
            self.wind_timer = max(self.wind_timer, 1.8)
        self.wind += (self.wind_target - self.wind) * min(1.0, dt * 1.8)

    # ------------------------------------------------------------------
    # События
    # ------------------------------------------------------------------

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit_game()

            if self.state == "MENU":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.btn_play.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.name_error = ""
                        self.state = "REGISTER"
                    elif self.btn_diff.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.state = "DIFFICULTY"
                    elif self.btn_rules.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.rules_page = 0
                        self.state = "RULES"
                    elif self.btn_records.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.reset_records_screen()
                        self.state = "RECORDS"
                    elif self.btn_sound_icon.collidepoint(event.pos):
                        self.toggle_sound()
                    elif self.btn_quit.collidepoint(event.pos):
                        self.quit_game()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.name_error = ""
                        self.state = "REGISTER"
                    elif event.key == pygame.K_2:
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.state = "DIFFICULTY"
                    elif event.key == pygame.K_3:
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.rules_page = 0
                        self.state = "RULES"
                    elif event.key == pygame.K_4:
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.reset_records_screen()
                        self.state = "RECORDS"
                    elif event.key == pygame.K_5:
                        self.quit_game()

            elif self.state == "DIFFICULTY":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.btn_preset_easy.collidepoint(event.pos):
                        self.apply_preset("easy")
                    elif self.btn_preset_normal.collidepoint(event.pos):
                        self.apply_preset("normal")
                    elif self.btn_preset_hard.collidepoint(event.pos):
                        self.apply_preset("hard")
                    elif self.btn_diff_back.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.state = "MENU"
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = "MENU"

            elif self.state == "RULES":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.btn_rules_prev.collidepoint(event.pos):
                        if self.rules_page > 0:
                            play_snd(SND_CLICK, self.sound_enabled)
                            self.rules_page -= 1
                    elif self.btn_rules_next.collidepoint(event.pos):
                        if self.rules_page < 1:
                            play_snd(SND_CLICK, self.sound_enabled)
                            self.rules_page += 1
                    elif self.btn_rules_back.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.state = "MENU"
                    elif self.btn_rules_about.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.about_back_state = "RULES"
                        self.state = "ABOUT"
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.state = "MENU"
                    elif event.key == pygame.K_LEFT and self.rules_page > 0:
                        self.rules_page -= 1
                    elif event.key == pygame.K_RIGHT and self.rules_page < 1:
                        self.rules_page += 1

            elif self.state == "ABOUT":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.btn_back.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.state = self.about_back_state
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = self.about_back_state

            elif self.state == "REGISTER":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.state = "MENU"
                    elif event.key == pygame.K_RETURN:
                        name = self.player_name.strip()
                        if not name:
                            self.name_error = "Введите имя - без него рекорд не сохранится"
                            play_snd(SND_ERROR, self.sound_enabled)
                        else:
                            self.player_name = name[:MAX_NAME_LEN]
                            self.name_error = ""
                            play_snd(SND_CLICK, self.sound_enabled)
                            self.start_game()
                    elif event.key == pygame.K_BACKSPACE:
                        self.player_name = self.player_name[:-1]
                        self.name_error = ""
                    else:
                        # В имя разрешены только буквы, первая всегда заглавная.
                        if len(self.player_name) < MAX_NAME_LEN and event.unicode.isalpha():
                            char = event.unicode
                            if not self.player_name:
                                char = char.upper()
                            self.player_name += char
                            self.name_error = ""

            elif self.state == "PLAYING":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.charging = False
                    play_snd(SND_CLICK, self.sound_enabled)
                    self.state = "PAUSED"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.btn_pause.collidepoint(event.pos):
                        self.charging = False
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.state = "PAUSED"
                    elif not self.arrow_active and self.arrows_left > 0:
                        self.charging = True
                        self.power = 0.22
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    if self.charging and not self.arrow_active:
                        self.launch_arrow()

            elif self.state == "PAUSED":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = "PLAYING"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.btn_resume.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.state = "PLAYING"
                    elif self.btn_pause_menu.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        if self.score > 0:
                            _, save_error = save_record(self.player_name, self.score)
                            if save_error:
                                self.notify_error(save_error)
                        self.state = "MENU"

            elif self.state == "GAME_OVER":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.start_game()
                    elif event.key == pygame.K_RETURN:
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.reset_records_screen()
                        self.state = "RECORDS"
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "MENU"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.btn_again.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.start_game()
                    elif self.btn_records_over.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.reset_records_screen()
                        self.state = "RECORDS"
                    elif self.btn_menu_over.collidepoint(event.pos):
                        self.state = "MENU"

            elif self.state == "RECORDS":
                visible = self.get_filtered_records()
                max_scroll = max(0, len(visible) - 10)

                if event.type == pygame.MOUSEWHEEL:
                    self.records_scroll = clamp(self.records_scroll - event.y, 0, max_scroll)
                elif event.type == pygame.KEYDOWN:
                    if self.records_search_active:
                        if event.key == pygame.K_ESCAPE:
                            self.records_search = ""
                            self.records_search_active = False
                            self.records_scroll = 0
                            self.confirm_clear = False
                        elif event.key == pygame.K_RETURN:
                            self.records_search_active = False
                        elif event.key == pygame.K_BACKSPACE:
                            self.records_search = self.records_search[:-1]
                            self.records_scroll = 0
                            self.confirm_clear = False
                        elif event.key in (pygame.K_UP, pygame.K_DOWN):
                            step = -1 if event.key == pygame.K_UP else 1
                            self.records_scroll = clamp(self.records_scroll + step, 0, max_scroll)
                        elif event.unicode and event.unicode.isprintable() and len(self.records_search) < 24:
                            self.records_search += event.unicode
                            self.records_scroll = 0
                            self.confirm_clear = False
                    else:
                        if event.key == pygame.K_ESCAPE:
                            if self.records_search:
                                self.records_search = ""
                                self.records_scroll = 0
                            else:
                                self.state = "MENU"
                        elif event.key == pygame.K_DOWN:
                            self.records_scroll = clamp(self.records_scroll + 1, 0, max_scroll)
                        elif event.key == pygame.K_UP:
                            self.records_scroll = clamp(self.records_scroll - 1, 0, max_scroll)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.btn_rec_back.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.state = "MENU"
                    elif self.btn_sort_name.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.records_sort = "name"
                        self.records_scroll = 0
                        self.confirm_clear = False
                    elif self.btn_sort_score.collidepoint(event.pos):
                        play_snd(SND_CLICK, self.sound_enabled)
                        self.records_sort = "score"
                        self.records_scroll = 0
                        self.confirm_clear = False
                    elif self.search_rect.collidepoint(event.pos):
                        self.records_search_active = True
                    else:
                        self.records_search_active = False
                        if self.btn_rec_clear.collidepoint(event.pos):
                            play_snd(SND_CLICK, self.sound_enabled)
                            if not visible:
                                continue
                            if not self.confirm_clear:
                                self.confirm_clear = True
                            else:
                                clear_all_records()
                                self.records_scroll = 0
                                self.records_search = ""
                                self.confirm_clear = False

    def reset_records_screen(self):
        self.records_scroll = 0
        self.records_search = ""
        self.records_search_active = False
        self.confirm_clear = False

    def get_filtered_records(self):
        return sorted_records(self.records_sort, self.records_search)

    # ------------------------------------------------------------------
    # Логика игры
    # ------------------------------------------------------------------

    def launch_arrow(self):
        self.charging = False
        self.arrow_active = True
        self.arrows_left -= 1
        self.shots_fired += 1
        self.arrow_x = float(BOW_POS[0])
        self.arrow_y = float(BOW_POS[1])
        speed = 850.0 + self.power * 850.0
        self.arrow_vx = math.cos(self.aim_angle) * speed
        self.arrow_vy = math.sin(self.aim_angle) * speed
        self.arrow_trail.clear()
        self.is_fire_arrow = self.streak >= 2
        play_snd(SND_FIRE if self.is_fire_arrow else SND_SHOOT, self.sound_enabled)
        play_snd(SND_WHOOSH, self.sound_enabled)

    def update(self, dt):
        dt_sec = dt / 1000.0
        self.anim_time += dt_sec
        if self.error_timer > 0:
            self.error_timer = max(0.0, self.error_timer - dt_sec)
        self.update_effects(dt_sec)

        if self.round_banner_timer > 0:
            self.round_banner_timer = max(0.0, self.round_banner_timer - dt_sec)

        if self.state != "PLAYING":
            return

        self.update_wind(dt_sec)

        mx, my = pygame.mouse.get_pos()
        bow_screen_x = BOW_POS[0] - self.cam_x
        dx = max(20, mx - bow_screen_x)
        dy = my - BOW_POS[1]
        self.aim_angle = clamp(math.atan2(dy, dx), -1.32, 0.25)

        if self.charging:
            self.power = min(1.0, self.power + dt_sec * 1.05)

        for target in self.targets:
            target.update(dt_sec)

        if self.arrow_active:
            self.update_arrow(dt_sec)

        self.update_camera(dt_sec)

    def update_camera(self, dt):
        """Камера следит за стрелой и плавно возвращается к лучнику."""
        limit = WORLD_W - WIDTH
        if self.charging:
            self.preview_timer = 0.0
        if self.arrow_active:
            self.cam_target = clamp(self.arrow_x - WIDTH * 0.42, 0, limit)
            self.cam_hold = 0.9
            speed = 5.0
        elif self.cam_hold > 0:
            self.cam_hold -= dt
            self.cam_target = self.cam_x
            speed = 5.0
        elif self.preview_timer > 0:
            self.preview_timer -= dt
            alive = [t.base_x for t in self.targets if t.alive]
            center = sum(alive) / len(alive) if alive else WORLD_W * 0.6
            self.cam_target = clamp(center - WIDTH * 0.55, 0, limit)
            speed = 6.0
        else:
            self.cam_target = 0
            speed = 7.0
        self.cam_x += (self.cam_target - self.cam_x) * min(1.0, dt * speed)

    def update_effects(self, dt_sec):
        for bird in self.birds:
            bird["x"] += bird["vx"] * dt_sec
            if bird["x"] > WIDTH + 20:
                bird["x"] = -20
                bird["y"] = random.uniform(90, 300)
            elif bird["x"] < -20:
                bird["x"] = WIDTH + 20
                bird["y"] = random.uniform(90, 300)
        for particle in self.particles[:]:
            particle.update(dt_sec)
            if particle.life <= 0:
                self.particles.remove(particle)
        for text in self.float_texts[:]:
            text.update(dt_sec)
            if text.life <= 0:
                self.float_texts.remove(text)
        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt_sec)

    def update_arrow(self, dt_sec):
        self.arrow_trail.append((self.arrow_x, self.arrow_y))
        if len(self.arrow_trail) > 14:
            self.arrow_trail.pop(0)

        previous_x = self.arrow_x
        previous_y = self.arrow_y

        self.arrow_vx += self.wind * 1500.0 * dt_sec
        self.arrow_vy += 1450.0 * dt_sec
        self.arrow_x += self.arrow_vx * dt_sec
        self.arrow_y += self.arrow_vy * dt_sec

        if self.is_fire_arrow:
            self.particles.append(Particle(
                self.arrow_x, self.arrow_y,
                random.choice([FIRE, FIRE_LIGHT]), speed=60, size=5, life=0.4, gravity=-30
            ))

        hit_target = None
        for target in self.targets:
            if target.alive and target.segment_hit(previous_x, previous_y, self.arrow_x, self.arrow_y):
                hit_target = target
                break

        if hit_target is not None:
            self.arrow_active = False
            self.register_hit(hit_target)
            return

        if self.arrow_y >= GROUND_Y - 8:
            self.arrow_active = False
            self.register_miss(on_ground=True)
            return

        if self.arrow_x > WORLD_W + 40 or self.arrow_x < -40:
            self.arrow_active = False
            self.register_miss(on_ground=False)
            return

    def register_hit(self, target):
        self.cam_hold = 0.9
        if target.hp > 1:
            # Первое попадание - скол: броня треснула, но мишень цела.
            target.hp -= 1
            self.shake_timer = 0.18
            self.add_particles(target.x, target.y, (198, 206, 216), 14)
            self.float_texts.append(
                FloatingText("СКОЛ!", target.x, target.y - 60, (205, 212, 222))
            )
            play_snd(SND_HIT, self.sound_enabled)
            self.is_fire_arrow = False
            self.resolve_shot()
            return

        target.alive = False
        self.streak += 1
        self.best_streak = max(self.best_streak, self.streak)
        self.hits += 1
        # Попадание ближе к центру - "в яблочко", дает +50% очков.
        distance = math.hypot(self.arrow_x - target.x, self.arrow_y - target.y)
        bullseye = distance <= target.radius * 0.5
        fire_mult = 2 if self.is_fire_arrow else 1
        diff_mult = self.get_score_multiplier()
        gained = int(round(target.points * fire_mult * diff_mult))
        if bullseye:
            gained = int(round(gained * 1.5))
        self.score += gained
        self.shake_timer = 0.22
        self.add_particles(target.x, target.y,
                           GOLD_LIGHT if not self.is_fire_arrow else FIRE_LIGHT,
                           36 if bullseye else 24)
        label = f"+{gained}"
        if bullseye:
            label += "  В ЯБЛОЧКО!"
        if self.is_fire_arrow:
            label += "  ОГОНЬ x2!"
        self.float_texts.append(FloatingText(label, target.x, target.y - 36,
                                             (255, 240, 180) if bullseye else GOLD_LIGHT))
        play_snd(SND_FIRE if self.is_fire_arrow
                 else SND_BULLSEYE if (bullseye or target.points >= 150) else SND_HIT,
                 self.sound_enabled)
        self.is_fire_arrow = False
        self.resolve_shot()

    def register_miss(self, on_ground=True):
        self.arrow_active = False
        self.cam_hold = 0.9
        self.streak = 0
        self.is_fire_arrow = False
        self.shake_timer = 0.12
        # Частицы и текст - в мировых координатах, ровно там, где упала стрела.
        hit_x = clamp(self.arrow_x, 12, WORLD_W - 12)
        if on_ground:
            hit_y = GROUND_Y - 4
        else:
            hit_y = clamp(self.arrow_y, 80, GROUND_Y - 20)
        self.add_particles(hit_x, hit_y, (206, 198, 180), 12)
        self.float_texts.append(FloatingText("Мимо!", hit_x, hit_y - 34, DANGER))
        play_snd(SND_MISS, self.sound_enabled)
        self.resolve_shot()

    def resolve_shot(self):
        alive_count = sum(1 for target in self.targets if target.alive)
        if alive_count == 0:
            bonus = int(round(100 * self.get_score_multiplier()))
            self.score += bonus
            self.rounds_cleared += 1
            self.float_texts.append(
                FloatingText(f"Все суры сбиты! +{bonus}", WIDTH // 2, 220, GOLD_LIGHT, life=1.6)
            )
            if self.arrows_left <= 0:
                self.finish_game("quiver")
                return
            self.round_num += 1
            self.spawn_targets()
            self.roll_wind()
            self.round_banner_timer = 1.5
            return

        if self.arrows_left <= 0:
            self.finish_game("quiver")

    def add_particles(self, x, y, color, count):
        for _ in range(count):
            self.particles.append(Particle(x, y, color, speed=random.uniform(70, 210)))

    # ------------------------------------------------------------------
    # Отрисовка фона
    # ------------------------------------------------------------------

    def draw_background(self, surface=None, cam=0):
        surface = surface or screen
        cam = clamp(cam, 0, WORLD_W - WIDTH)
        surface.blit(self.sky_surface, (0, 0))
        surface.blit(self.far_hills, (-int(cam * 0.30), 0))
        surface.blit(self.near_hills, (-int(cam * 0.55), 0))
        surface.blit(self.ground_surface, (-int(cam), 0))

        # Травинки, летящие по ветру (с параллаксом камеры).
        wind_dx = self.wind * 220.0 + 4.0
        grass_span = WIDTH + 40
        for blade in self.grass:
            blade[0] += wind_dx * 0.016
            if blade[0] > WIDTH + 20:
                blade[0] = -20
                blade[1] = random.uniform(GROUND_Y - 10, HEIGHT)
            if blade[0] < -20:
                blade[0] = WIDTH + 20
            blade[2] += 0.02
            x = int((blade[0] - cam * 0.9) % grass_span) - 20
            y = int(blade[1] + math.sin(blade[2]) * 2)
            pygame.draw.line(surface, (196, 188, 132), (x, y), (x + 11, y - 3), 1)

        # Порывы ветра в воздухе (с параллаксом камеры).
        wind_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        streak_span = WIDTH + 80
        for streak in self.wind_streaks:
            streak[0] += wind_dx * streak[3] * 0.016
            if streak[0] > WIDTH + 60:
                streak[0] = -60
                streak[1] = random.uniform(90, GROUND_Y - 70)
            if streak[0] < -60:
                streak[0] = WIDTH + 60
            length = streak[2]
            x = (streak[0] - cam * 0.65) % streak_span - 40
            y = streak[1]
            alpha = int(46 + 44 * streak[3])
            pygame.draw.line(wind_overlay, (255, 244, 214, alpha), (x - length, y), (x, y), 1)
            pygame.draw.line(wind_overlay, (255, 244, 214, alpha // 2),
                             (x - length - 16, y + 1), (x - length, y + 1), 1)
        surface.blit(wind_overlay, (0, 0))

        # Живые птицы в небе.
        t = self.anim_time
        for bird in self.birds:
            bx = int(bird["x"])
            by = int(bird["y"] + math.sin(t * 2.0 + bird["phase"]) * 3)
            flap = math.sin(t * 9.0 + bird["phase"]) * 3
            pygame.draw.lines(surface, (46, 40, 58), False,
                              [(bx - 5, by + flap), (bx, by), (bx + 5, by + flap)], 1)

        # Дым поднимается из юрт.
        smoke = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for yurt_x in (600, 1250, 1850):
            sx = yurt_x - int(cam)
            if -80 <= sx <= WIDTH + 80:
                base_y = GROUND_Y - 82
                for k in range(3):
                    age = (t * 0.35 + k * 0.33) % 1.0
                    px = sx + math.sin(t * 1.3 + k * 2 + yurt_x) * 5 + age * 14 + self.wind * 120 * age
                    py = base_y - age * 55
                    radius = int(3 + age * 6)
                    alpha = int(85 * (1.0 - age))
                    pygame.draw.circle(smoke, (208, 205, 212, alpha), (int(px), int(py)), radius)
        surface.blit(smoke, (0, 0))

    def draw_flag(self, surface=None):
        """Флаг Бурятии колышется на ветру. Показывается только в главном меню."""
        surface = surface or screen
        pole_x = 52
        pole_top = GROUND_Y - 232
        pygame.draw.line(surface, WOOD, (pole_x, GROUND_Y), (pole_x, pole_top), 5)
        pygame.draw.circle(surface, GOLD, (pole_x, pole_top - 3), 5)

        flag_left = pole_x + 3
        flag_top = GROUND_Y - 218
        flag_height = 84
        flag_width = 92
        wave = self.anim_time * 3.0
        sway = abs(self.wind) * 40

        def flag_shift(fx):
            # Даже в штиль флаг слегка колышется, на ветру сильнее.
            spread = (fx - flag_left) / flag_width
            return math.sin(wave + (fx - flag_left) * 0.06) * (9 + sway) * spread

        stripes = [
            (34, 116, 205),     # синий
            (244, 244, 244),    # белый
            (244, 190, 54),     # жёлтый
        ]
        stripe_h = flag_height / 3
        steps = 10
        for index, color in enumerate(stripes):
            top = flag_top + index * stripe_h
            bottom = flag_top + (index + 1) * stripe_h
            points = [(flag_left, top + flag_shift(flag_left))]
            for step in range(1, steps + 1):
                fx = flag_left + flag_width * step / steps
                points.append((fx, top + flag_shift(fx)))
            for step in range(steps, -1, -1):
                fx = flag_left + flag_width * step / steps
                points.append((fx, bottom + flag_shift(fx)))
            pygame.draw.polygon(surface, color, points)

    # ------------------------------------------------------------------
    # Отрисовка мира
    # ------------------------------------------------------------------

    def draw_world(self, offset=(0, 0), surface=None):
        surface = surface or screen
        for target in self.targets:
            if target.alive:
                draw_target(surface, target, offset)

        # Прицельная траектория (на «Мастере» ее нет - только чутье).
        if self.charging and not self.arrow_active and self.current_diff().get("aim_guide", True):
            self.draw_trajectory(offset, surface)

        # Стрела.
        if self.arrow_active:
            self.draw_arrow(offset, surface)

        # Частицы.
        for particle in self.particles:
            particle.draw(surface, offset)

        # Лучник.
        draw_archer(
            surface, ARCHER_X + offset[0], GROUND_Y + offset[1],
            self.aim_angle, self.power, self.charging, self.is_fire_arrow,
            ARCHER_SCALE, (0, 0), not self.arrow_active, self.anim_time
        )

        for text in self.float_texts:
            text.draw(surface, offset, font_small)

    def draw_trajectory(self, offset, surface=None):
        surface = surface or screen
        sim_x = float(BOW_POS[0])
        sim_y = float(BOW_POS[1])
        speed = 850.0 + self.power * 850.0
        vx = math.cos(self.aim_angle) * speed
        vy = math.sin(self.aim_angle) * speed
        step = 1.0 / 60.0
        base = FIRE_LIGHT if self.streak >= 2 else (240, 232, 210)
        trail = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        total = 30
        for index in range(total):
            vx += self.wind * 1500.0 * step
            vy += 1450.0 * step
            sim_x += vx * step
            sim_y += vy * step
            if sim_y >= GROUND_Y - 6:
                break
            if index % 2 == 0:
                # Подсказка гаснет уже на середине дуги - прицел только примерный.
                fade = 1.0 - index / (total * 0.6)
                if fade <= 0:
                    break
                alpha = int(200 * fade)
                pygame.draw.circle(
                    trail, (*base, alpha),
                    (int(sim_x + offset[0]), int(sim_y + offset[1])), 2
                )
        surface.blit(trail, (0, 0))

    def draw_arrow(self, offset, surface=None):
        surface = surface or screen
        ox, oy = offset
        core = FIRE_LIGHT if self.is_fire_arrow else (255, 250, 228)
        glow_color = FIRE if self.is_fire_arrow else (255, 205, 120)
        n = max(1, len(self.arrow_trail))
        glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for index, (tx, ty) in enumerate(self.arrow_trail):
            ratio = (index + 1) / n
            gx = int(tx + ox)
            gy = int(ty + oy)
            pygame.draw.circle(glow, (*glow_color, int(95 * ratio)), (gx, gy), max(2, int(8 * ratio)))

        angle = math.atan2(self.arrow_vy, self.arrow_vx)
        tip_x = self.arrow_x + math.cos(angle) * 28
        tip_y = self.arrow_y + math.sin(angle) * 28
        tail_x = self.arrow_x - math.cos(angle) * 26
        tail_y = self.arrow_y - math.sin(angle) * 26
        pygame.draw.line(glow, (*glow_color, 130),
                         (tail_x + ox, tail_y + oy), (tip_x + ox, tip_y + oy), 6)
        surface.blit(glow, (0, 0))

        for index, (tx, ty) in enumerate(self.arrow_trail):
            ratio = (index + 1) / n
            pygame.draw.circle(surface, core, (int(tx + ox), int(ty + oy)), max(1, int(3 * ratio)))
        pygame.draw.line(surface, core, (tail_x + ox, tail_y + oy), (tip_x + ox, tip_y + oy), 2)
        pygame.draw.circle(surface, (255, 255, 255) if not self.is_fire_arrow else FIRE_LIGHT,
                           (int(tip_x + ox), int(tip_y + oy)), 3)

    def render_scene(self, shake=(0, 0)):
        """Рисует мир с параллаксом и камерой, которая следует за стрелой."""
        cam = self.cam_x
        self.draw_background(screen, cam)
        self.draw_world((shake[0] - cam, shake[1]), screen)
        self.draw_power_bar(screen, cam)

    def draw_hud(self):
        pygame.draw.rect(screen, PANEL, (0, 0, WIDTH, 66))
        pygame.draw.line(screen, BORDER, (0, 65), (WIDTH, 65), 1)

        draw_text(screen, f"{self.player_name}  ·  {self.current_preset_name()}", font_small, MUTED,
                  topleft=(22, 9))
        draw_text(screen, f"{self.score}", font_h1, GOLD_LIGHT, topleft=(22, 25))

        wind_dir = "→" if self.wind > 0.005 else "←" if self.wind < -0.005 else "•"
        wind_value = int(round(abs(self.wind) * 100))
        draw_text(screen, f"Ветер   {wind_dir} {wind_value}", font_small, MUTED, topleft=(240, 35))
        draw_text(screen, f"Стрелы   {self.arrows_left} / {self.total_arrows}", font_small, TEXT, topleft=(390, 35))
        draw_text(screen, f"Заход   {self.round_num}", font_small, TEXT, topleft=(520, 35))

        if self.streak >= 2:
            draw_flame_icon(screen, (646, 38), 7)
            draw_text(screen, f"Огонь ×2   серия {self.streak}", font_small, FIRE_LIGHT,
                      topleft=(660, 35))
        elif self.streak > 0:
            draw_text(screen, f"серия {self.streak}", font_tiny, MUTED, topleft=(660, 37))

        draw_round_rect(screen, self.btn_pause, PANEL_LIGHT, 9, BORDER_LIGHT, 1)
        pygame.draw.rect(screen, TEXT, (self.btn_pause.x + 11, self.btn_pause.y + 9, 4, 16))
        pygame.draw.rect(screen, TEXT, (self.btn_pause.x + 21, self.btn_pause.y + 9, 4, 16))

    def draw_power_bar(self, surface=None, cam=0):
        surface = surface or screen
        if not self.charging:
            return
        bar = pygame.Rect(ARCHER_X - 85 - int(cam), GROUND_Y - 190, 110, 8)
        draw_round_rect(surface, bar, (10, 16, 27), 4, BORDER, 1)
        fill_width = int((bar.width - 4) * self.power)
        if fill_width > 0:
            fill = pygame.Rect(bar.x + 2, bar.y + 2, fill_width, bar.height - 4)
            color = FIRE if self.power > 0.82 else GOLD
            draw_round_rect(surface, fill, color, 3)

    def draw_round_banner(self):
        if self.round_banner_timer <= 0:
            return
        alpha = clamp(self.round_banner_timer / 1.5, 0.0, 1.0)
        image = font_h1.render(f"ЗАХОД {self.round_num}", True, GOLD_LIGHT)
        image.set_alpha(int(255 * alpha))
        screen.blit(image, image.get_rect(center=(WIDTH // 2, 180)))

    # ------------------------------------------------------------------
    # Экраны
    # ------------------------------------------------------------------

    def draw_menu(self):
        self.draw_background()
        self.draw_flag()
        draw_text(screen, "СУРХАРБАН: ОГНЕННАЯ СТРЕЛА", font_title, GOLD_LIGHT,
                  center=(WIDTH // 2, 76), shadow=True)
        draw_text(screen, "Бурятская стрельба из традиционного лука", font_text, TEXT,
                  center=(WIDTH // 2, 116))
        draw_text(
            screen,
            f"{self.current_diff()['arrows']} стрел   ·   ×{self.get_score_multiplier()}",
            font_tiny, MUTED, center=(WIDTH // 2, 142)
        )

        draw_button(screen, self.btn_play, "Играть", GREEN)
        draw_button(screen, self.btn_diff, f"Сложность: {self.current_preset_name()}", PANEL_LIGHT)
        draw_button(screen, self.btn_rules, "Правила", PANEL_LIGHT)
        draw_button(screen, self.btn_records, "Рекорды", PANEL_LIGHT)
        draw_button(screen, self.btn_quit, "Выход", (92, 45, 52), TEXT, border_color=DANGER)

        draw_sound_icon(screen, self.btn_sound_icon, self.sound_enabled,
                        self.btn_sound_icon.collidepoint(pygame.mouse.get_pos()))
        draw_text(screen, "Мышь - прицел · ЛКМ - выстрел · ESC - пауза",
                  font_tiny, TEXT, center=(WIDTH // 2, 640))

    def draw_difficulty(self):
        self.draw_background()
        draw_panel(screen, pygame.Rect(200, 100, 600, 500), fill=PANEL, border=BORDER, radius=18, shadow=True)
        draw_text(screen, "СЛОЖНОСТЬ", font_h1, GOLD_LIGHT, center=(WIDTH // 2, 142), shadow=True)
        draw_text(screen, "Выберите уровень турнира", font_small, MUTED,
                  center=(WIDTH // 2, 172))

        active = self.diff_idx
        easy_rect = self.btn_preset_easy
        normal_rect = self.btn_preset_normal
        hard_rect = self.btn_preset_hard

        draw_button(
            screen, easy_rect, "Новичок", GREEN, TEXT,
            font=font_button, border_color=GOLD_LIGHT if active == 0 else BORDER_LIGHT,
            border_width=3 if active == 0 else 1
        )
        draw_button(
            screen, normal_rect, "Охотник", PANEL_LIGHT, TEXT,
            font=font_button, border_color=GOLD_LIGHT if active == 1 else BORDER_LIGHT,
            border_width=3 if active == 1 else 1
        )
        draw_button(
            screen, hard_rect, "Мастер", DANGER, TEXT,
            font=font_button, border_color=GOLD_LIGHT if active == 2 else BORDER_LIGHT,
            border_width=3 if active == 2 else 1
        )
        if active == 0:
            draw_check_icon(screen, (easy_rect.right - 24, easy_rect.centery))
        elif active == 1:
            draw_check_icon(screen, (normal_rect.right - 24, normal_rect.centery))
        else:
            draw_check_icon(screen, (hard_rect.right - 24, hard_rect.centery))

        diff = self.current_diff()
        pygame.draw.line(screen, BORDER, (250, 422), (750, 422), 1)
        draw_text(screen, f"Выбрано: {diff['name']}   ·   {diff['arrows']} стрел   ·   ×{diff['mult']}",
                  font_sub, GOLD_LIGHT, center=(WIDTH // 2, 448))
        draw_text(screen, diff["desc"], font_small, MUTED, center=(WIDTH // 2, 476))

        draw_button(screen, self.btn_diff_back, "Готово (ESC)", PANEL_LIGHT, font=font_small)

    def draw_rules(self):
        self.draw_background()
        draw_panel(screen, pygame.Rect(70, 40, 860, 620), fill=PANEL, border=BORDER, radius=18, shadow=True)
        title = "КАК ИГРАТЬ" if self.rules_page == 0 else "МИШЕНИ И ЗАХОД"
        subtitle = ("Коротко: что делать" if self.rules_page == 0
                    else "Сколько дают и когда заканчивается турнир")
        draw_text(screen, title, font_h1, GOLD_LIGHT, center=(WIDTH // 2, 78), shadow=True)
        draw_text(screen, subtitle, font_small, MUTED, center=(WIDTH // 2, 108))

        if self.rules_page == 0:
            left_x, right_x = 110, 540
            draw_text(screen, "ЦЕЛЬ", font_small, GOLD, topleft=(left_x, 150))
            draw_wrapped_text(
                screen,
                "Сбей как можно больше мишеней, пока не закончатся стрелы.",
                font_small, TEXT, (left_x, 180), 350, 20
            )
            draw_text(screen, "УПРАВЛЕНИЕ", font_small, GOLD, topleft=(left_x, 268))
            controls = [
                "Мышь - прицел.",
                "Зажми ЛКМ - лук натягивается.",
                "Отпусти ЛКМ - выстрел.",
                "ESC - пауза.",
            ]
            y = 298
            for line in controls:
                draw_text(screen, line, font_small, TEXT, topleft=(left_x, y))
                y += 26

            draw_text(screen, "ВЕТЕР", font_small, GOLD, topleft=(right_x, 150))
            draw_wrapped_text(
                screen,
                "Ветер сносит стрелу. Смотри на стрелку сверху, траву и флаг.",
                font_small, TEXT, (right_x, 180), 350, 20
            )
            draw_wrapped_text(
                screen,
                "Ветер вправо - целься левее. Ветер влево - целься правее.",
                font_small, MUTED, (right_x, 230), 350, 20
            )
            draw_text(screen, "Порывы ветра резко усиливают снос.", font_tiny, MUTED,
                      topleft=(right_x, 274))
            draw_text(screen, "ОГОНЬ ×2", font_small, GOLD, topleft=(right_x, 300))
            draw_wrapped_text(
                screen,
                "2 попадания подряд - следующая стрела дает ×2 очков.",
                font_small, TEXT, (right_x, 330), 350, 20
            )

            draw_round_rect(screen, pygame.Rect(110, 420, 780, 62), (22, 30, 46), 10, BORDER, 1)
            draw_text(screen, "Суры далеко за краем экрана - камера летит за стрелой.",
                      font_small, TEXT, center=(WIDTH // 2, 441))
            draw_text(screen, "Тяни сильнее для дальних, при ветре бери поправку.",
                      font_small, TEXT, center=(WIDTH // 2, 461))
        else:
            left_x, right_x = 110, 540
            draw_text(screen, "МИШЕНИ", font_small, GOLD, topleft=(left_x, 150))
            grid_x = left_x + 14
            target_keys = ["near", "mid", "far", "air", "air_small", "gold"]
            for index, key in enumerate(target_keys):
                row_y = 182 + index * 34
                data = TARGET_DATA[key]
                icon_size = 18 if key == "air_small" else 26
                draw_target_icon(screen, key, (grid_x + 18, row_y + 12), icon_size)
                draw_text(screen, data["name"], font_small, TEXT, topleft=(grid_x + 42, row_y + 4))
                value = font_small.render(str(data["points"]), True, GOLD_LIGHT)
                screen.blit(value, value.get_rect(topright=(grid_x + 360, row_y + 4)))
            fire_y = 182 + len(target_keys) * 34 + 8
            draw_flame_icon(screen, (grid_x + 18, fire_y + 12), 8)
            draw_text(screen, "Огненная стрела", font_small, TEXT, topleft=(grid_x + 42, fire_y + 4))
            value = font_small.render("×2", True, FIRE_LIGHT)
            screen.blit(value, value.get_rect(topright=(grid_x + 360, fire_y + 4)))
            draw_text(screen, "Золотой сур - «Охотник» и «Мастер».", font_tiny, MUTED,
                      topleft=(grid_x, fire_y + 34))
            draw_text(screen, "Малый диск - только «Мастер».", font_tiny, MUTED,
                      topleft=(grid_x, fire_y + 52))
            draw_text(screen, "Попадание в центр - бонус «В яблочко».", font_tiny, MUTED,
                      topleft=(grid_x, fire_y + 70))
            draw_text(screen, "Дальний сур бронирован - нужно два попадания.", font_tiny, MUTED,
                      topleft=(grid_x, fire_y + 88))

            draw_text(screen, "ЗАХОД", font_small, GOLD, topleft=(right_x, 150))
            bullets = [
                "Сбей все мишени - бонус +100 и новый заход.",
                "Стрелы не пополняются.",
                "Стрелы закончились - турнир завершен.",
                "Последняя стрела всегда долетает.",
                "Рекорд сохраняется автоматически.",
            ]
            y = 182
            for line in bullets:
                lines = wrap_text(line, font_small, 350)
                draw_wrapped_text(screen, line, font_small, TEXT, (right_x, y), 350, 19)
                y += len(lines) * 19 + 12

        prev_disabled = self.rules_page == 0
        next_disabled = self.rules_page == 1
        draw_button(
            screen, self.btn_rules_prev, "← Назад",
            (38, 44, 58) if prev_disabled else PANEL_LIGHT,
            MUTED if prev_disabled else TEXT,
            font=font_small, border_color=BORDER if prev_disabled else BORDER_LIGHT
        )
        draw_button(
            screen, self.btn_rules_next, "Дальше →",
            (38, 44, 58) if next_disabled else PANEL_LIGHT,
            MUTED if next_disabled else TEXT,
            font=font_small, border_color=BORDER if next_disabled else BORDER_LIGHT
        )
        draw_text(screen, f"{self.rules_page + 1} / 2", font_small, MUTED,
                  center=(WIDTH // 2, 528))

        draw_button(screen, self.btn_rules_back, "В меню (ESC)", PANEL_LIGHT, font=font_small)
        draw_button(screen, self.btn_rules_about, "О Сурхарбане", PANEL_LIGHT, font=font_small)

    def draw_about(self):
        self.draw_background()
        draw_panel(screen, pygame.Rect(100, 50, 800, 600), fill=PANEL, border=BORDER, radius=18, shadow=True)
        draw_text(screen, "О СУРХАРБАНЕ", font_h1, GOLD_LIGHT, center=(WIDTH // 2, 92), shadow=True)
        draw_text(screen, "Буряты, праздник и традиции метких стрелков", font_small, MUTED,
                  center=(WIDTH // 2, 122))
        pygame.draw.line(screen, BORDER, (500, 150), (500, 430), 1)

        left_x = 140
        right_x = 520
        draw_text(screen, "БУРЯТЫ", font_sub, GOLD, topleft=(left_x, 160))
        draw_wrapped_text(
            screen,
            "Коренной народ Сибири, живущий вокруг Байкала и в забайкальских степях. "
            "Буряты берегут язык, обычаи, буддийские и шаманские традиции, коневодство и стрельбу из лука.",
            font_small, TEXT, (left_x, 188), 340, 20
        )
        draw_text(screen, "СУРХАРБАН", font_sub, GOLD, topleft=(left_x, 300))
        draw_wrapped_text(
            screen,
            "Древний бурятский праздник, который называют «тремя играми мужей»: "
            "стрельба из лука, борьба бухэ барилдаан и конные скачки. Праздник встречают летом, всей общиной.",
            font_small, TEXT, (left_x, 328), 340, 20
        )

        draw_text(screen, "СУР И МЭРГЭН", font_sub, GOLD, topleft=(right_x, 160))
        draw_wrapped_text(
            screen,
            "Сур - традиционная кожаная мишень, по которой стреляли лучники. "
            "Мэргэн - меткий стрелок и герой эпоса. В игре сур становится целью, а огненная стрела - наградой за серию.",
            font_small, TEXT, (right_x, 188), 340, 20
        )
        draw_text(screen, "ФЛАГ И СТЕПЬ", font_sub, GOLD, topleft=(right_x, 300))
        draw_wrapped_text(
            screen,
            "Над степью на высоком столбе развевается флаг. "
            "Он показывает направление ветра, а закатное солнце и сопки создают атмосферу праздника.",
            font_small, TEXT, (right_x, 328), 340, 20
        )

        draw_round_rect(screen, pygame.Rect(140, 452, 720, 58), (22, 30, 46), 10, BORDER, 1)
        draw_text(
            screen,
            "Игра создана с уважением к бурятской культуре. Это учебный проект, а не историческая реконструкция.",
            font_tiny, MUTED, center=(500, 481)
        )

        back_label = "Назад к правилам (ESC)" if self.about_back_state == "RULES" else "Назад (ESC)"
        draw_button(screen, self.btn_back, back_label, PANEL_LIGHT, font=font_small)

    def draw_register(self):
        self.draw_background()
        draw_panel(screen, pygame.Rect(210, 180, 580, 340), fill=(12, 22, 40), border=GOLD, radius=18)
        draw_text(screen, "РЕГИСТРАЦИЯ ЛУЧНИКА", font_h1, GOLD_LIGHT, center=(WIDTH // 2, 220), shadow=True)
        draw_text(screen, "Введите имя для таблицы рекордов турнира.", font_text, TEXT,
                  center=(WIDTH // 2, 258))

        border_color = DANGER if self.name_error else BORDER_LIGHT
        draw_round_rect(screen, self.input_rect, TEXT, 10, border_color, 2)
        cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
        name_image = font_sub.render(self.player_name + cursor, True, PANEL)
        screen.blit(name_image, name_image.get_rect(center=self.input_rect.center))

        if self.name_error:
            draw_text(screen, self.name_error, font_small, DANGER, center=(WIDTH // 2, 382))
        else:
            draw_text(screen, f"Имя состоит из букв, до {MAX_NAME_LEN} символов. Первая буква станет заглавной.",
                      font_tiny, MUTED, center=(WIDTH // 2, 382))

        draw_text(screen, "ENTER - выйти на рубеж   •   ESC - назад", font_small, TEXT,
                  center=(WIDTH // 2, 428))
        draw_text(screen, "Совет: короткое имя удобнее в таблице рекордов.", font_tiny, TEXT,
                  center=(WIDTH // 2, 458))

    def draw_playing(self):
        offset = (0, 0)
        if self.shake_timer > 0:
            offset = (random.randint(-5, 5), random.randint(-4, 4))

        self.render_scene(offset)
        self.draw_hud()
        self.draw_round_banner()

        draw_text(screen, "ESC - пауза   •   ЛКМ - натяжение и выстрел", font_tiny, TEXT,
                  topleft=(WIDTH - 360, HEIGHT - 24))

        if self.shake_timer > 0:
            vignette = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(vignette, (210, 60, 45, 35), (0, 0, WIDTH, HEIGHT), width=10)
            screen.blit(vignette, (0, 0))

    def draw_paused(self):
        self.render_scene()
        self.draw_hud()

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((2, 8, 16, 165))
        screen.blit(overlay, (0, 0))

        draw_panel(screen, pygame.Rect(310, 225, 380, 250), fill=(12, 22, 40), border=GOLD, radius=18)
        draw_text(screen, "ПАУЗА", font_h1, GOLD_LIGHT, center=(WIDTH // 2, 268), shadow=True)
        draw_text(screen, f"Счет: {self.score}   •   Попаданий: {self.hits}   •   Заход: {self.round_num}",
                  font_small, TEXT, center=(WIDTH // 2, 302))
        draw_button(screen, self.btn_resume, "Продолжить (ESC)", GREEN)
        draw_button(screen, self.btn_pause_menu, "Выйти в меню", (92, 45, 52), TEXT, border_color=DANGER)

    def draw_game_over(self):
        self.render_scene()

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((2, 8, 16, 150))
        screen.blit(overlay, (0, 0))

        draw_panel(screen, pygame.Rect(120, 120, 760, 460), fill=(12, 22, 40), border=GOLD, radius=18)
        draw_text(screen, "ТУРНИР ЗАВЕРШЕН", font_h1, GOLD_LIGHT, center=(WIDTH // 2, 162), shadow=True)
        draw_text(screen, f"Лучник: {self.player_name}", font_text, TEXT, center=(WIDTH // 2, 206))
        draw_text(screen, f"{self.score} очков", font_title, GOLD_LIGHT, center=(WIDTH // 2, 256), shadow=True)

        if self.new_record:
            badge = pygame.Rect(WIDTH // 2 - 145, 292, 290, 34)
            draw_round_rect(screen, badge, GREEN, 9, BORDER_LIGHT, 1)
            draw_text(screen, "НОВЫЙ ЛИЧНЫЙ РЕКОРД", font_small, TEXT, center=badge.center)
        else:
            draw_text(screen, f"Лучший результат: {self.best_score}", font_small, MUTED,
                      center=(WIDTH // 2, 309))

        draw_round_rect(screen, pygame.Rect(170, 344, 660, 84), (22, 30, 46), 10, BORDER, 1)
        draw_text(screen, f"Точность: {self.accuracy():.0f}%   •   Попаданий: {self.hits}   •   Лучшая серия: {self.best_streak}",
                  font_small, TEXT, center=(WIDTH // 2, 370))
        draw_text(screen, f"Заходов пройдено: {self.rounds_cleared}   •   Стрел выпущено: {self.shots_fired}",
                  font_tiny, MUTED, center=(WIDTH // 2, 402))

        draw_button(screen, self.btn_again, "Еще раз (ПРОБЕЛ)", GREEN, font=font_small)
        draw_button(screen, self.btn_records_over, "Рекорды (ENTER)", PANEL_LIGHT, font=font_small)
        draw_button(screen, self.btn_menu_over, "В меню (ESC)", (92, 45, 52), TEXT,
                    font=font_small, border_color=DANGER)

    def draw_records(self):
        self.draw_background()
        draw_panel(screen, pygame.Rect(80, 40, 840, 620), fill=(12, 22, 40), border=GOLD, radius=18)
        draw_text(screen, "ТАБЛИЦА РЕКОРДОВ", font_h1, GOLD_LIGHT, center=(WIDTH // 2, 78), shadow=True)

        name_active = self.records_sort == "name"
        score_active = self.records_sort == "score"
        draw_button(screen, self.btn_sort_name, "По имени А → Я",
                    GOLD if name_active else PANEL_LIGHT, PANEL if name_active else TEXT,
                    font=font_small, border_color=GOLD if name_active else (74, 82, 116))
        draw_button(screen, self.btn_sort_score, "По очкам 1 → 0",
                    GOLD if score_active else PANEL_LIGHT, PANEL if score_active else TEXT,
                    font=font_small, border_color=GOLD if score_active else (74, 82, 116))

        search_border = GOLD_LIGHT if self.records_search_active else BORDER
        draw_round_rect(screen, self.search_rect, PANEL_LIGHT, 10, search_border, 1)
        search_text = self.records_search
        if not search_text and not self.records_search_active:
            search_text = "Поиск по имени..."
        if self.records_search_active and (pygame.time.get_ticks() // 500) % 2 == 0:
            search_text += "|"
        draw_text(screen, search_text, font_small, TEXT if self.records_search else MUTED,
                  topleft=(self.search_rect.x + 12, self.search_rect.y + 12))

        records = self.get_filtered_records()
        header_y = 174
        draw_text(screen, "№", font_small, MUTED, topleft=(125, header_y))
        draw_text(screen, "ИМЯ ЛУЧНИКА", font_small, MUTED, topleft=(175, header_y))
        draw_text(screen, "ЛУЧШИЙ СЧЕТ", font_small, MUTED, topleft=(720, header_y))
        pygame.draw.line(screen, (74, 82, 116), (110, 200), (890, 200), 2)

        if not records:
            message = ("Никого не найдено. Измените запрос." if self.records_search
                       else "Пока нет ни одного рекорда. Сделайте первый выстрел!")
            draw_text(screen, message, font_text, TEXT, center=(WIDTH // 2, 320))
        else:
            visible = records[self.records_scroll:self.records_scroll + 10]
            for index, (name, score) in enumerate(visible):
                real_index = self.records_scroll + index + 1
                y = 214 + index * 30
                rank_color = MUTED
                if self.records_sort == "score" and real_index == 1:
                    rank_color = GOLD_LIGHT
                elif self.records_sort == "score" and real_index == 2:
                    rank_color = SILVER
                elif self.records_sort == "score" and real_index == 3:
                    rank_color = BRONZE
                draw_text(screen, f"{real_index}", font_small, rank_color, topleft=(125, y))
                draw_text(screen, name, font_text, TEXT, topleft=(175, y))
                score_image = font_text.render(f"{score} очк.", True, GOLD_LIGHT)
                screen.blit(score_image, score_image.get_rect(topright=(890, y)))

            if len(records) > 10:
                draw_text(screen, f"Показано {self.records_scroll + 1}–{min(len(records), self.records_scroll + 10)} из {len(records)}   •   колесо мыши или ↑ / ↓",
                          font_tiny, MUTED, center=(WIDTH // 2, 518))
            else:
                draw_text(screen, f"Всего записей: {len(records)}", font_tiny, MUTED,
                          center=(WIDTH // 2, 518))

        draw_text(screen, "Поиск: кликните по полю и начните вводить имя. ESC - сбросить поиск.",
                  font_tiny, MUTED, center=(WIDTH // 2, 542))

        draw_button(screen, self.btn_rec_back, "В меню (ESC)", PANEL_LIGHT, font=font_small)
        if records:
            clear_text = "Точно очистить?" if self.confirm_clear else "Очистить рекорды"
            clear_color = DANGER if self.confirm_clear else (92, 45, 52)
        else:
            clear_text = "Очистить рекорды"
            clear_color = (54, 60, 80)
        draw_button(screen, self.btn_rec_clear, clear_text, clear_color, TEXT,
                    font=font_small, border_color=DANGER if self.confirm_clear else (74, 82, 116))

    # ------------------------------------------------------------------
    # Главный цикл
    # ------------------------------------------------------------------

    def draw(self):
        if self.state == "MENU":
            self.draw_menu()
        elif self.state == "DIFFICULTY":
            self.draw_difficulty()
        elif self.state == "RULES":
            self.draw_rules()
        elif self.state == "ABOUT":
            self.draw_about()
        elif self.state == "REGISTER":
            self.draw_register()
        elif self.state == "PLAYING":
            self.draw_playing()
        elif self.state == "PAUSED":
            self.draw_paused()
        elif self.state == "GAME_OVER":
            self.draw_game_over()
        elif self.state == "RECORDS":
            self.draw_records()
        self.draw_toast()

    def draw_toast(self):
        """Сообщение об ошибке внизу справа (вместо вылета игры)."""
        if self.error_timer <= 0 or not self.error_message:
            return
        lines = wrap_text("Ошибка: " + self.error_message, font_tiny, 380)[:4]
        if not lines:
            return
        width = max(font_tiny.size(line)[0] for line in lines) + 24
        height = len(lines) * 16 + 14
        box = pygame.Rect(WIDTH - 16 - width, HEIGHT - 16 - height, width, height)
        draw_round_rect(screen, box, (48, 22, 28), 9, DANGER, 1)
        for index, line in enumerate(lines):
            draw_text(screen, line, font_tiny, (255, 214, 208),
                      topleft=(box.x + 12, box.y + 7 + index * 16))

    def run(self):
        logged = 0
        while True:
            dt = clock.tick(FPS)
            try:
                self.handle_events()
                self.update(dt)
                self.draw()
                pygame.display.flip()
            except SystemExit:
                raise
            except Exception as error:
                # Не даём игре вылететь: пишем ошибку в лог и показываем внизу справа.
                import traceback
                if logged < 5:
                    try:
                        with open("surkharban_error.log", "a", encoding="utf-8") as log:
                            traceback.print_exc(file=log)
                    except OSError:
                        pass
                logged += 1
                self.charging = False
                self.arrow_active = False
                self.notify_error(f"{type(error).__name__}: {error}")
                try:
                    self.draw_toast()
                    pygame.display.flip()
                except Exception:
                    pass
