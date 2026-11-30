import array
import random
import pygame
from settings import *

RATE = 22050
sounds = {}
muted = False


def make_sound(freq, length, volume, noise=False, slide=0):
    count = int(RATE * length)
    data = array.array("h")
    phase = 0.0
    for i in range(count):
        t = i / count
        phase = phase + (freq + slide * t) / RATE
        if noise:
            wave = random.uniform(-1, 1)
        elif phase % 1 < 0.5:
            wave = 1
        else:
            wave = -1
        data.append(int(32767 * volume * wave * (1 - t)))
    return pygame.mixer.Sound(buffer=data.tobytes())


def load_sounds():
    try:
        sounds["shoot"] = make_sound(170, 0.12, 0.3, False, -80)
        sounds["shotgun"] = make_sound(90, 0.2, 0.4, True)
        sounds["cop"] = make_sound(260, 0.08, 0.15, False, -100)
        sounds["hit"] = make_sound(120, 0.2, 0.3, False, -80)
        sounds["hurt"] = make_sound(220, 0.08, 0.2, False, -120)
        sounds["boom"] = make_sound(60, 0.5, 0.5, True)
        sounds["click"] = make_sound(200, 0.05, 0.1)
        sounds["cash"] = make_sound(500, 0.12, 0.2, False, 300)
        sounds["crash"] = make_sound(70, 0.15, 0.35)
        sounds["siren1"] = make_sound(700, 0.35, 0.1)
        sounds["siren2"] = make_sound(950, 0.35, 0.1)
        sounds["engine"] = make_sound(45, 0.2, 0.15)
    except Exception:
        print("Звук не работает")


def play(name):
    if muted == False and name in sounds:
        sounds[name].play()


def toggle_mute():
    global muted
    muted = not muted
