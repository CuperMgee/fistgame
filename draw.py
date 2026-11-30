import math
import pygame
from settings import *
import world

screen = None
font_small = None
font_medium = None
font_big = None
font_title = None


def setup():
    global screen, font_small, font_medium, font_big, font_title
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Street Crime 2D")
    names = "arial,dejavusans,liberationsans"
    font_small = pygame.font.SysFont(names, 14)
    font_medium = pygame.font.SysFont(names, 18, True)
    font_big = pygame.font.SysFont(names, 24, True)
    font_title = pygame.font.SysFont("impact,arialblack,arial", 64)


def draw_text(text, font, color, x, y, align="left"):
    image = font.render(text, True, color)
    rect = image.get_rect()
    if align == "center":
        rect.center = (x, y)
    elif align == "right":
        rect.topright = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(image, rect)


def draw_panel(x, y, w, h, alpha):
    surface = pygame.Surface((w, h), pygame.SRCALPHA)
    surface.fill((0, 0, 0, alpha))
    screen.blit(surface, (x, y))


def draw_star(x, y, r, color):
    points = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        if i % 2 == 0:
            size = r
        else:
            size = r * 0.45
        points.append((x + math.cos(angle) * size, y + math.sin(angle) * size))
    pygame.draw.polygon(screen, color, points)


def draw_rotated(x, y, angle, points, color):
    new_points = []
    for px, py in points:
        nx = x + px * math.cos(angle) - py * math.sin(angle)
        ny = y + px * math.sin(angle) + py * math.cos(angle)
        new_points.append((nx, ny))
    pygame.draw.polygon(screen, color, new_points)


def rotate_point(x, y, angle, px, py):
    nx = x + px * math.cos(angle) - py * math.sin(angle)
    ny = y + px * math.sin(angle) + py * math.cos(angle)
    return (nx, ny)


def draw_person(x, y, angle, phase, body, skin, hair, armed, hat=None, light=None, money=False):
    swing = math.sin(phase / 6) * 3.5
    dark = (30, 30, 30)
    pygame.draw.circle(screen, dark, rotate_point(x, y, angle, swing, -4), 3)
    pygame.draw.circle(screen, dark, rotate_point(x, y, angle, -swing, 4), 3)

    draw_rotated(x, y, angle, [(-4, -8), (4, -8), (4, 8), (-4, 8)], body)
    pygame.draw.circle(screen, body, rotate_point(x, y, angle, 0, -8), 4)
    pygame.draw.circle(screen, body, rotate_point(x, y, angle, 0, 8), 4)

    
    if armed:
        
        left_hand = rotate_point(x, y, angle, 12, -2.5)
        right_hand = rotate_point(x, y, angle, 12, 2.5)
        pygame.draw.line(screen, body, rotate_point(x, y, angle, 0, -8), left_hand, 4)
        pygame.draw.line(screen, body, rotate_point(x, y, angle, 0, 8), right_hand, 4)
        pygame.draw.line(screen, dark, rotate_point(x, y, angle, 10, 0), rotate_point(x, y, angle, 22, 0), 3)
        pygame.draw.circle(screen, skin, left_hand, 2.5)
        pygame.draw.circle(screen, skin, right_hand, 2.5)
    else:
        
        left_hand = rotate_point(x, y, angle, -swing, -10)
        right_hand = rotate_point(x, y, angle, swing, 10)
        pygame.draw.line(screen, body, rotate_point(x, y, angle, 0, -8), left_hand, 4)
        pygame.draw.line(screen, body, rotate_point(x, y, angle, 0, 8), right_hand, 4)
        pygame.draw.circle(screen, skin, left_hand, 2.5)
        pygame.draw.circle(screen, skin, right_hand, 2.5)

    
    if money:
        pygame.draw.circle(screen, (255, 210, 60), rotate_point(x, y, angle, -4, 0), 2)

   
    pygame.draw.circle(screen, skin, (x, y), 5.5)
    pygame.draw.circle(screen, hair, rotate_point(x, y, angle, -1.5, 0), 4.5)

   
    if hat is not None:
        pygame.draw.circle(screen, hat, (x, y), 6.5)
        draw_rotated(x, y, angle, [(4, -4), (10, -3), (10, 3), (4, 4)], (15, 20, 50))

    
    if light is not None:
        pygame.draw.circle(screen, light, rotate_point(x, y, angle, 0, 8), 2.5)


def draw_roads(cam_x, cam_y):
    line_color = (216, 200, 74)
    for i in range(BLOCKS):
        
        x = i * BLOCK + 45 - cam_x
        if x > -5 and x < WIDTH + 5:
            y0 = int(max(0, cam_y)) // 44 * 44
            while y0 < min(WORLD, cam_y + HEIGHT):
                pygame.draw.line(screen, line_color, (x, y0 - cam_y), (x, y0 + 22 - cam_y), 3)
                y0 = y0 + 44
        
        y = i * BLOCK + 45 - cam_y
        if y > -5 and y < HEIGHT + 5:
            x0 = int(max(0, cam_x)) // 44 * 44
            while x0 < min(WORLD, cam_x + WIDTH):
                pygame.draw.line(screen, line_color, (x0 - cam_x, y), (x0 + 22 - cam_x, y), 3)
                x0 = x0 + 44


def draw_buildings(cam_x, cam_y):
    first_i = max(0, int(cam_x // BLOCK))
    last_i = min(BLOCKS - 1, int((cam_x + WIDTH) // BLOCK))
    first_j = max(0, int(cam_y // BLOCK))
    last_j = min(BLOCKS - 1, int((cam_y + HEIGHT) // BLOCK))
    for i in range(first_i, last_i + 1):
        for j in range(first_j, last_j + 1):
            x = i * BLOCK + 100 - cam_x
            y = j * BLOCK + 100 - cam_y
            r, g, b = building_colors[(i * 7 + j * 13) % 6]
            light = (min(255, r + 25), min(255, g + 25), min(255, b + 25))
            dark = (r // 2, g // 2, b // 2)
            pygame.draw.rect(screen, (154, 154, 148), (x - 8, y - 8, 206, 206))   # тротуар
            pygame.draw.rect(screen, (r, g, b), (x, y, 190, 190))                 # здание
            pygame.draw.rect(screen, light, (x + 14, y + 14, 162, 162))           # крыша
            pygame.draw.rect(screen, dark, (x + 30 + (i * 5 % 3) * 30, y + 30, 36, 26))
            pygame.draw.rect(screen, dark, (x + 110, y + (j * 7 % 4) * 25 + 80, 30, 40))


def draw_cars(cam_x, cam_y):
    for car in game["cars"]:
        x = car["x"] - cam_x
        y = car["y"] - cam_y
        if x > -50 and x < WIDTH + 50 and y > -50 and y < HEIGHT + 50:
            color = car["color"]
            if car["hp"] < 35:
                color = (68, 68, 68)     
            a = car["angle"]
            draw_rotated(x, y, a, [(-20, -11), (20, -11), (20, 11), (-20, 11)], color)
            draw_rotated(x, y, a, [(2, -8), (11, -8), (11, 8), (2, 8)], (26, 42, 58))
            draw_rotated(x, y, a, [(18, -9), (21, -9), (21, -4), (18, -4)], (255, 233, 160))
            draw_rotated(x, y, a, [(18, 4), (21, 4), (21, 9), (18, 9)], (255, 233, 160))
            if car is game["player"]["car"]:
                head = rotate_point(x, y, a, -1, 0)
                pygame.draw.circle(screen, (235, 190, 150), head, 5)
                pygame.draw.circle(screen, (40, 30, 25), rotate_point(x, y, a, -2.5, 0), 4)


def draw_world():
    p = game["player"]
    cam_x = p["x"] - WIDTH / 2      
    cam_y = p["y"] - HEIGHT / 2

    screen.fill((11, 12, 14))
    pygame.draw.rect(screen, (58, 61, 68), (-cam_x, -cam_y, WORLD, WORLD))
    draw_roads(cam_x, cam_y)
    draw_buildings(cam_x, cam_y)
    draw_cars(cam_x, cam_y)

    
    for npc in game["npcs"]:
        x = npc["x"] - cam_x
        y = npc["y"] - cam_y
        if x > -30 and x < WIDTH + 30 and y > -30 and y < HEIGHT + 30:
            has_money = npc["money"] > 0
            draw_person(x, y, npc["angle"], npc["x"] + npc["y"], npc["color"],
                        npc["skin"], npc["hair"], False, None, None, has_money)

    
    for cop in game["cops"]:
        x = cop["x"] - cam_x
        y = cop["y"] - cam_y
        if int(game["time"] * 6) % 2 == 0:
            light = (255, 48, 48)
        else:
            light = (48, 144, 255)
        draw_person(x, y, cop["angle"], cop["x"] + cop["y"], (42, 79, 191),
                    (235, 190, 150), (35, 30, 30), True, (25, 40, 110), light, False)

    
    if p["car"] is None:
        draw_person(WIDTH / 2, HEIGHT / 2, p["angle"], p["x"] + p["y"], (232, 120, 40),
                    (235, 190, 150), (40, 30, 25), True, None, None, False)

    
    for b in game["bullets"]:
        if b["mine"]:
            color = (255, 243, 160)
        else:
            color = (255, 112, 80)
        start = (b["x"] - cam_x, b["y"] - cam_y)
        end = (b["x"] - b["vx"] * 0.02 - cam_x, b["y"] - b["vy"] * 0.02 - cam_y)
        pygame.draw.line(screen, color, start, end, 2)

    
    for t in game["texts"]:
        draw_text(t["text"], font_medium, t["color"], t["x"] - cam_x, t["y"] - cam_y, "center")


def draw_minimap():
    p = game["player"]
    size = 140
    scale = size / WORLD
    left = WIDTH - size - 10
    top = HEIGHT - size - 10
    pygame.draw.rect(screen, (0, 0, 0), (left - 2, top - 2, size + 4, size + 4))
    pygame.draw.rect(screen, (58, 61, 68), (left, top, size, size))
    for i in range(BLOCKS):
        for j in range(BLOCKS):
            pygame.draw.rect(screen, (106, 106, 102),
                             (left + (i * BLOCK + 100) * scale, top + (j * BLOCK + 100) * scale, 190 * scale, 190 * scale))
    for car in game["cars"]:
        pygame.draw.rect(screen, (232, 192, 48), (left + car["x"] * scale - 1, top + car["y"] * scale - 1, 3, 3))
    for cop in game["cops"]:
        pygame.draw.rect(screen, (74, 128, 255), (left + cop["x"] * scale - 2, top + cop["y"] * scale - 2, 4, 4))
    pygame.draw.rect(screen, (255, 255, 255), (left + p["x"] * scale - 3, top + p["y"] * scale - 3, 6, 6))


def draw_hud():
    p = game["player"]

    
    draw_panel(10, 10, 210, 64, 140)
    pygame.draw.rect(screen, (51, 51, 51), (18, 18, 194, 14))
    hp_part = p["hp"] / game["max_hp"]
    if hp_part < 0:
        hp_part = 0
    pygame.draw.rect(screen, (216, 58, 58), (18, 18, 194 * hp_part, 14))
    draw_text("$ " + str(p["money"]), font_big, WHITE, 18, 40)

    
    stars = int(math.ceil(game["wanted"]))
    for i in range(5):
        if i >= 5 - stars:
            color = (255, 77, 77)
        else:
            color = (90, 90, 90)
        draw_star(WIDTH - 24 - i * 26, 28, 11, color)
    draw_text(levels[game["level"]]["name"], font_medium, WHITE, WIDTH - 12, 46, "right")

    
    draw_panel(10, HEIGHT - 52, 250, 42, 140)
    if p["car"] is not None:
        draw_text("За рулём · пробел — тормоз", font_medium, (255, 207, 112), 20, HEIGHT - 48)
        draw_text("E — выйти", font_small, (187, 187, 187), 20, HEIGHT - 28)
    else:
        weapon_text = weapons[p["weapon"]]["name"] + " · " + str(p["ammo"][p["weapon"]])
        draw_text(weapon_text, font_medium, (255, 207, 112), 20, HEIGHT - 48)
        draw_text("1 · 2 · 3 — сменить оружие", font_small, (187, 187, 187), 20, HEIGHT - 28)

    hint = ""
    if p["car"] is None:
        if world.find_nearest(game["cars"], 60) is not None:
            hint = "E — сесть в машину"
        else:
            npc = world.find_nearest(game["npcs"], 45)
            if npc is not None and npc["money"] > 0:
                hint = "F — ограбить"
    if hint != "":
        draw_text(hint, font_big, (255, 255, 255), WIDTH / 2, HEIGHT - 60, "center")

    # сообщение сверху
    if game["message_timer"] > 0:
        draw_text(game["message"], font_big, (255, 211, 77), WIDTH / 2, 50, "center")

    draw_minimap()
