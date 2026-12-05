"""Procedural sound effects."""

import math
import random
import struct
import pygame


def generate_tone(freq_start, freq_end, duration_sec, volume=0.3, wave_type="sine"):
    if not pygame.mixer.get_init():
        return None
    sample_rate = 44100
    n_samples = int(sample_rate * duration_sec)
    buf = bytearray()
    for i in range(n_samples):
        t = i / sample_rate
        progress = i / max(1, n_samples)
        freq = freq_start + (freq_end - freq_start) * progress
        envelope = math.sin(math.pi * min(1.0, progress * 7.0)) * (1.0 - progress)
        phase = 2.0 * math.pi * freq * t
        if wave_type == "sine":
            raw = math.sin(phase)
        elif wave_type == "square":
            raw = 1.0 if math.sin(phase) >= 0 else -1.0
        else:
            raw = random.uniform(-1.0, 1.0)
        sample = int(max(-32767, min(32767, raw * volume * envelope * 32767)))
        buf.extend(struct.pack("<h", sample))
    try:
        return pygame.mixer.Sound(buffer=bytes(buf))
    except pygame.error:
        return None


def generate_arrow_thud():
    """Глухой удар стрелы о землю с коротким хрустом."""
    if not pygame.mixer.get_init():
        return None
    sample_rate = 44100
    n_samples = int(sample_rate * 0.24)
    buf = bytearray()
    for i in range(n_samples):
        t = i / sample_rate
        progress = i / max(1, n_samples)
        attack = min(1.0, progress * 60.0)
        thud = math.sin(2.0 * math.pi * 95.0 * t) * math.exp(-progress * 12.0) * 0.55
        crack = random.uniform(-1.0, 1.0) * math.exp(-progress * 28.0) * 0.30
        sample = int(max(-32767, min(32767, (thud + crack) * attack * 32767)))
        buf.extend(struct.pack("<h", sample))
    try:
        return pygame.mixer.Sound(buffer=bytes(buf))
    except pygame.error:
        return None


def generate_whoosh():
    """Свист стрелы в полёте: шум со сдвигом тона вниз."""
    if not pygame.mixer.get_init():
        return None
    sample_rate = 44100
    n_samples = int(sample_rate * 0.5)
    buf = bytearray()
    for i in range(n_samples):
        t = i / sample_rate
        progress = i / max(1, n_samples)
        freq = 1500.0 - 900.0 * progress
        envelope = math.sin(math.pi * progress) * (1.0 - progress * 0.6)
        tone = math.sin(2.0 * math.pi * freq * t) * 0.35
        noise = random.uniform(-1.0, 1.0) * 0.15
        sample = int(max(-32767, min(32767, (tone + noise) * envelope * 0.6 * 32767)))
        buf.extend(struct.pack("<h", sample))
    try:
        return pygame.mixer.Sound(buffer=bytes(buf))
    except pygame.error:
        return None


SND_SHOOT = generate_tone(320, 720, 0.15, 0.24, "sine")
SND_HIT = generate_tone(470, 820, 0.18, 0.28, "sine")
SND_BULLSEYE = generate_tone(620, 1180, 0.28, 0.30, "sine")
SND_FIRE = generate_tone(720, 1320, 0.24, 0.30, "sine")
SND_MISS = generate_arrow_thud()
SND_WHOOSH = generate_whoosh()
SND_CLICK = generate_tone(520, 620, 0.06, 0.13, "sine")
SND_WIN = generate_tone(440, 880, 0.45, 0.24, "sine")
SND_LOSE = generate_tone(260, 90, 0.46, 0.24, "sine")
SND_ERROR = generate_tone(220, 170, 0.18, 0.20, "square")


def play_snd(sound, enabled=True):
    if enabled and sound is not None:
        try:
            sound.play()
        except pygame.error:
            pass
