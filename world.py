
import math
import random
from settings import *


def distance(x1, y1, x2, y2):
    return math.hypot(x1 - x2, y1 - y2)


def is_wall(x, y, r):
  
    if x < r or y < r or x > WORLD - r or y > WORLD - r:
        return True
    a = x % BLOCK
    b = y % BLOCK
    if a > 100 - r and a < 290 + r and b > 100 - r and b < 290 + r:
        return True
    return False


def random_place(r, min_dist=0):
    for i in range(60):
        x = random.uniform(40, WORLD - 80)
        y = random.uniform(40, WORLD - 80)
        if is_wall(x, y, r):
            continue
        if min_dist > 0 and "player" in game:
            p = game["player"]
            if distance(x, y, p["x"], p["y"]) < min_dist:
                continue
        return x, y
    return BLOCK * 5 + 45, BLOCK * 3 + 45


def move(obj, dx, dy, r):
    if is_wall(obj["x"] + dx, obj["y"], r) == False:
        obj["x"] = obj["x"] + dx
    if is_wall(obj["x"], obj["y"] + dy, r) == False:
        obj["y"] = obj["y"] + dy


def make_car():
    x, y = random_place(24, 300)
    if x % BLOCK < 100 or x % BLOCK > 290:
        angle = math.pi / 2
    else:
        angle = 0
    if random.random() < 0.5:
        angle = angle + math.pi
    color = (random.randint(60, 230), random.randint(60, 230), random.randint(60, 230))
    car = {"x": x, "y": y, "angle": angle, "speed": 0, "hp": 100, "dead": False, "color": color}
    game["cars"].append(car)


def make_npc():
    if random.random() < 0.5:
        x, y = random_place(10, 0)
    else:
        x, y = random_place(10, 500)
    color = (random.randint(90, 220), random.randint(90, 220), random.randint(90, 220))
    npc = {"x": x, "y": y, "angle": random.uniform(0, 7), "hp": 40,
           "money": random.randint(15, 175), "timer": random.uniform(0, 3),
           "flee": 0, "dead": False, "color": color,
           "skin": random.choice(skin_tones), "hair": random.choice(hair_colors)}
    game["npcs"].append(npc)


def make_cop(x, y):
    cop = {"x": x, "y": y, "hp": 60, "shoot_timer": 1, "side": 0,
           "side_timer": 0, "angle": 0, "dead": False}
    game["cops"].append(cop)


def find_nearest(items, max_dist):
    p = game["player"]
    best = None
    best_dist = max_dist
    for item in items:
        d = distance(item["x"], item["y"], p["x"], p["y"])
        if d < best_dist and item["dead"] == False:
            best_dist = d
            best = item
    return best
