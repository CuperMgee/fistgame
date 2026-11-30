
import os
import pygame


WIDTH = 1100
HEIGHT = 700

BLOCK = 300
BLOCKS = 10
WORLD = BLOCK * BLOCKS

CAR_COUNT = 22   
NPC_COUNT = 50   

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "save.json")

ORANGE = (255, 159, 28)
WHITE = (241, 237, 228)


weapons = {
    "pistol": {"name": "Пистолет", "delay": 0.35, "damage": 25, "bullets": 1, "spread": 0.03, "speed": 700},
    "smg": {"name": "Автомат", "delay": 0.09, "damage": 14, "bullets": 1, "spread": 0.1, "speed": 800},
    "shotgun": {"name": "Дробовик", "delay": 0.8, "damage": 16, "bullets": 6, "spread": 0.28, "speed": 650},
}


levels = {
    "easy": {"name": "Лёгкий", "hp": 150, "cop_damage": 4, "cop_speed": 95, "cop_count": 1, "decay": 0.08},
    "normal": {"name": "Средний", "hp": 100, "cop_damage": 7, "cop_speed": 120, "cop_count": 1.6, "decay": 0.05},
    "hard": {"name": "Сложный", "hp": 80, "cop_damage": 11, "cop_speed": 145, "cop_count": 2.4, "decay": 0.03},
}


building_colors = [(122, 92, 88), (92, 107, 122), (110, 122, 92),
                   (122, 110, 138), (138, 122, 92), (92, 122, 116)]

skin_tones = [(235, 190, 150), (210, 160, 120), (170, 120, 85), (120, 80, 55)]
hair_colors = [(40, 30, 25), (90, 60, 35), (200, 170, 80), (130, 130, 130), (160, 50, 30)]


KEY_W = pygame.KSCAN_W
KEY_A = pygame.KSCAN_A
KEY_S = pygame.KSCAN_S
KEY_D = pygame.KSCAN_D
KEY_E = pygame.KSCAN_E
KEY_F = pygame.KSCAN_F
KEY_M = pygame.KSCAN_M
KEY_UP = pygame.KSCAN_UP
KEY_DOWN = pygame.KSCAN_DOWN
KEY_LEFT = pygame.KSCAN_LEFT
KEY_RIGHT = pygame.KSCAN_RIGHT
KEY_SPACE = pygame.KSCAN_SPACE
KEY_1 = pygame.KSCAN_1
KEY_2 = pygame.KSCAN_2
KEY_3 = pygame.KSCAN_3


game = {
    "mode": "menu",          
    "keys": [],              
    "mouse_down": False,     
    "weapon_choice": "pistol",
    "level_choice": "normal",
    "message": "",
    "message_timer": 0,
    "texts": [],
}
