
import math
import random
import json
import os
import pygame
from settings import *
import sound
import world




def pressed(key1, key2=None):
    if key1 in game["keys"]:
        return True
    if key2 is not None and key2 in game["keys"]:
        return True
    return False


def show_message(text):
    game["message"] = text
    game["message_timer"] = 2.5


def add_text(x, y, text, color):
    game["texts"].append({"x": x, "y": y, "text": text, "color": color, "time": 1.3})


def add_crime(amount):
    game["wanted"] = game["wanted"] + amount
    if game["wanted"] > 5:
        game["wanted"] = 5
    game["crime_timer"] = 0




def has_save():
    return os.path.exists(SAVE_FILE)


def save_game(manual):
    p = game["player"]
    x = p["x"]
    y = p["y"]
    if p["car"] is not None:
        x = p["car"]["x"]
        y = p["car"]["y"]
    data = {"level": game["level"], "wanted": game["wanted"], "x": x, "y": y,
            "hp": p["hp"], "money": p["money"], "weapon": p["weapon"], "ammo": p["ammo"]}
    try:
        file = open(SAVE_FILE, "w")
        json.dump(data, file)
        file.close()
        if manual:
            show_message("Игра сохранена")
        else:
            show_message("Автосохранение")
    except Exception:
        show_message("Не удалось сохранить")


def load_save():
    if has_save() == False:
        return None
    try:
        file = open(SAVE_FILE)
        data = json.load(file)
        file.close()
        return data
    except Exception:
        return None



def new_game(load):
    saved = None
    if load:
        saved = load_save()

    if saved is not None:
        level = saved["level"]
    else:
        level = game["level_choice"]
    info = levels[level]

    ammo = {"pistol": 60, "smg": 100, "shotgun": 20}
    if saved is None:
        ammo[game["weapon_choice"]] = ammo[game["weapon_choice"]] * 2

    player = {"x": BLOCK * 5 + 45, "y": BLOCK * 5 + 45, "angle": 0, "hp": info["hp"],
              "money": 0, "weapon": game["weapon_choice"], "ammo": ammo, "car": None}
    game["wanted"] = 0.0
    if saved is not None:
        player["x"] = saved["x"]
        player["y"] = saved["y"]
        player["hp"] = saved["hp"]
        player["money"] = saved["money"]
        player["weapon"] = saved["weapon"]
        player["ammo"] = saved["ammo"]
        game["wanted"] = saved["wanted"]

    game["player"] = player
    game["level"] = level
    game["max_hp"] = info["hp"]
    game["cars"] = []
    game["npcs"] = []
    game["cops"] = []
    game["bullets"] = []
    game["texts"] = []
    game["time"] = 0
    game["crime_timer"] = 9
    game["shoot_timer"] = 0
    game["cop_timer"] = 0
    game["siren_timer"] = 0
    game["save_timer"] = 0
    game["engine_timer"] = 0

    for i in range(CAR_COUNT):
        world.make_car()
    for i in range(NPC_COUNT):
        world.make_npc()

    if saved is not None:
        show_message("Сохранение загружено")
    else:
        show_message("Добро пожаловать в город!")
    game["mode"] = "play"


def respawn():
    p = game["player"]
    p["money"] = p["money"] // 2      
    p["hp"] = game["max_hp"]
    p["x"] = BLOCK * 5 + 45
    p["y"] = BLOCK * 5 + 45
    p["car"] = None
    game["wanted"] = 0
    game["cops"] = []
    game["bullets"] = []
    game["mode"] = "play"




def hurt_npc(npc, damage):
    npc["hp"] = npc["hp"] - damage
    npc["flee"] = 6          
    add_crime(0.15)
    if npc["hp"] <= 0 and npc["dead"] == False:
        npc["dead"] = True
        add_crime(0.6)
        if npc["money"] > 0:
            game["player"]["money"] = game["player"]["money"] + npc["money"]
            add_text(npc["x"], npc["y"], "+$" + str(npc["money"]), (124, 252, 124))
            npc["money"] = 0
        sound.play("hit")


def hurt_cop(cop, damage):
    cop["hp"] = cop["hp"] - damage
    if cop["hp"] <= 0 and cop["dead"] == False:
        cop["dead"] = True
        add_crime(0.5)
        ammo = game["player"]["ammo"]      
        ammo["pistol"] = ammo["pistol"] + 10
        ammo["smg"] = ammo["smg"] + 25
        ammo["shotgun"] = ammo["shotgun"] + 4
        add_text(cop["x"], cop["y"], "+патроны", (255, 211, 77))
        sound.play("hit")


def hurt_player(damage):
    p = game["player"]
    if p["car"] is not None:
        damage = damage * 0.6        
    p["hp"] = p["hp"] - damage
    sound.play("hurt")
    if p["hp"] <= 0 and game["mode"] == "play":
        p["car"] = None
        game["mode"] = "dead"


def shoot():
    p = game["player"]
    weapon = weapons[p["weapon"]]
    if p["ammo"][p["weapon"]] <= 0:
        sound.play("click")
        game["shoot_timer"] = 0.3
        return
    p["ammo"][p["weapon"]] = p["ammo"][p["weapon"]] - 1
    game["shoot_timer"] = weapon["delay"]
    for i in range(weapon["bullets"]):
        angle = p["angle"] + random.uniform(-1, 1) * weapon["spread"]
        bullet = {"x": p["x"] + math.cos(p["angle"]) * 14, "y": p["y"] + math.sin(p["angle"]) * 14,
                  "vx": math.cos(angle) * weapon["speed"], "vy": math.sin(angle) * weapon["speed"],
                  "life": 0.7, "mine": True, "damage": weapon["damage"]}
        game["bullets"].append(bullet)
    if p["weapon"] == "shotgun":
        sound.play("shotgun")
    else:
        sound.play("shoot")




def key_action(key):
    p = game["player"]
    if key == KEY_E:
        if p["car"] is not None:
            car = p["car"]
            angle = car["angle"] + math.pi / 2
            p["car"] = None
            p["x"] = car["x"] + math.cos(angle) * 30
            p["y"] = car["y"] + math.sin(angle) * 30
            if world.is_wall(p["x"], p["y"], 9):
                p["x"] = car["x"]
                p["y"] = car["y"]
        else:
            car = world.find_nearest(game["cars"], 60)
            if car is not None:
                p["car"] = car
                sound.play("click")
    elif key == KEY_F and p["car"] is None:
        npc = world.find_nearest(game["npcs"], 45)
        if npc is not None and npc["money"] > 0:
            p["money"] = p["money"] + npc["money"]
            add_text(npc["x"], npc["y"], "ограблен +$" + str(npc["money"]), (124, 252, 124))
            npc["money"] = 0
            npc["flee"] = 6
            add_crime(0.5)
            sound.play("cash")
    elif key == KEY_1:
        p["weapon"] = "pistol"
    elif key == KEY_2:
        p["weapon"] = "smg"
    elif key == KEY_3:
        p["weapon"] = "shotgun"



def update_player(dt):
    p = game["player"]
    mouse_x, mouse_y = pygame.mouse.get_pos()
    p["angle"] = math.atan2(mouse_y - HEIGHT / 2, mouse_x - WIDTH / 2)

    if p["car"] is None:
        dx = 0
        dy = 0
        if pressed(KEY_D, KEY_RIGHT):
            dx = dx + 1
        if pressed(KEY_A, KEY_LEFT):
            dx = dx - 1
        if pressed(KEY_S, KEY_DOWN):
            dy = dy + 1
        if pressed(KEY_W, KEY_UP):
            dy = dy - 1
        length = math.hypot(dx, dy)
        if length > 0:
            dx = dx / length
            dy = dy / length
        world.move(p, dx * 160 * dt, dy * 160 * dt, 9)
        if game["mouse_down"] and game["shoot_timer"] <= 0:
            shoot()


def update_cars(dt):
    p = game["player"]
    for car in game["cars"]:
        if car is p["car"]:
            if pressed(KEY_W, KEY_UP):
                car["speed"] = car["speed"] + 260 * dt
            if pressed(KEY_S, KEY_DOWN):
                car["speed"] = car["speed"] - 210 * dt
            if pressed(KEY_SPACE):
                car["speed"] = car["speed"] * (1 - 4 * dt)
            turn = 0
            if pressed(KEY_D, KEY_RIGHT):
                turn = turn + 1
            if pressed(KEY_A, KEY_LEFT):
                turn = turn - 1
            factor = car["speed"] / 120
            if factor > 1:
                factor = 1
            if factor < -1:
                factor = -1
            car["angle"] = car["angle"] + turn * 2.4 * dt * factor
            car["speed"] = car["speed"] * (1 - 1.1 * dt)
        else:
            car["speed"] = car["speed"] * (1 - 4 * dt)   

        if car["speed"] > 340:
            car["speed"] = 340
        if car["speed"] < -150:
            car["speed"] = -150

        new_x = car["x"] + math.cos(car["angle"]) * car["speed"] * dt
        new_y = car["y"] + math.sin(car["angle"]) * car["speed"] * dt
        if world.is_wall(new_x, new_y, 17):
            
            if abs(car["speed"]) > 60:
                car["hp"] = car["hp"] - abs(car["speed"]) / 9
                sound.play("crash")
            car["speed"] = car["speed"] * -0.35
        else:
            car["x"] = new_x
            car["y"] = new_y

        if car is p["car"]:
            p["x"] = car["x"]
            p["y"] = car["y"]
            if abs(car["speed"]) > 90:
                
                for npc in game["npcs"]:
                    if npc["dead"] == False and world.distance(npc["x"], npc["y"], car["x"], car["y"]) < 24:
                        hurt_npc(npc, 999)
                for cop in game["cops"]:
                    if cop["dead"] == False and world.distance(cop["x"], cop["y"], car["x"], car["y"]) < 24:
                        hurt_cop(cop, 999)

        if car["hp"] <= 0:
            car["dead"] = True
            add_text(car["x"], car["y"], "БУМ!", (255, 106, 61))
            sound.play("boom")
            if car is p["car"]:
                p["car"] = None
                hurt_player(45)

    alive = []
    for car in game["cars"]:
        if car["dead"] == False:
            alive.append(car)
    game["cars"] = alive
    while len(game["cars"]) < CAR_COUNT:
        world.make_car()

    if p["car"] is not None:
        game["engine_timer"] = game["engine_timer"] - dt
        if game["engine_timer"] <= 0:
            sound.play("engine")
            game["engine_timer"] = 0.2


def update_npcs(dt):
    p = game["player"]
    for npc in game["npcs"]:
        if npc["flee"] > 0:
            speed = 140
        else:
            speed = 45
        npc["flee"] = npc["flee"] - dt
        npc["timer"] = npc["timer"] - dt
        if npc["flee"] > 0:

            npc["angle"] = math.atan2(npc["y"] - p["y"], npc["x"] - p["x"])
        elif npc["timer"] < 0:

            npc["angle"] = npc["angle"] + random.uniform(-1.5, 1.5)
            npc["timer"] = random.uniform(1, 4)
        old_x = npc["x"]
        old_y = npc["y"]
        world.move(npc, math.cos(npc["angle"]) * speed * dt, math.sin(npc["angle"]) * speed * dt, 9)
        if world.distance(old_x, old_y, npc["x"], npc["y"]) < speed * dt * 0.3:
            npc["angle"] = npc["angle"] + math.pi / 2 + random.random()   # упёрся в стену

    alive = []
    for npc in game["npcs"]:
        if npc["dead"] == False:
            alive.append(npc)
    game["npcs"] = alive
    while len(game["npcs"]) < NPC_COUNT:
        world.make_npc()


def update_cops(dt):
    p = game["player"]
    info = levels[game["level"]]


    want = 0
    if game["wanted"] > 0:
        want = int(math.ceil(game["wanted"]) * info["cop_count"])


    game["cop_timer"] = game["cop_timer"] - dt
    if len(game["cops"]) < want and game["cop_timer"] < 0:
        game["cop_timer"] = 1.5
        angle = random.uniform(0, 7)
        dist = random.uniform(550, 800)
        x = p["x"] + math.cos(angle) * dist
        y = p["y"] + math.sin(angle) * dist
        if world.is_wall(x, y, 10) == False:
            world.make_cop(x, y)

    for cop in game["cops"]:
        d = world.distance(p["x"], p["y"], cop["x"], cop["y"])
        if d > 1400:
            cop["dead"] = True
        if game["wanted"] <= 0 and d > 450:
            cop["dead"] = True

        angle = math.atan2(p["y"] - cop["y"], p["x"] - cop["x"])
        cop["angle"] = angle


        if d > 200:
            speed = info["cop_speed"]
            old_x = cop["x"]
            old_y = cop["y"]
            world.move(cop, math.cos(angle + cop["side"]) * speed * dt,
                       math.sin(angle + cop["side"]) * speed * dt, 9)
            if world.distance(old_x, old_y, cop["x"], cop["y"]) < speed * dt * 0.3:

                if random.random() < 0.5:
                    cop["side"] = 1.3
                else:
                    cop["side"] = -1.3
                cop["side_timer"] = 0.7
        cop["side_timer"] = cop["side_timer"] - dt
        if cop["side_timer"] <= 0:
            cop["side"] = 0


        cop["shoot_timer"] = cop["shoot_timer"] - dt
        if d < 380 and game["wanted"] > 0 and cop["shoot_timer"] <= 0:
            cop["shoot_timer"] = random.uniform(0.7, 1.3)
            b = angle + random.uniform(-0.125, 0.125)
            bullet = {"x": cop["x"], "y": cop["y"], "vx": math.cos(b) * 480, "vy": math.sin(b) * 480,
                      "life": 1, "mine": False, "damage": info["cop_damage"]}
            game["bullets"].append(bullet)
            sound.play("cop")

    alive = []
    for cop in game["cops"]:
        if cop["dead"] == False:
            alive.append(cop)
    game["cops"] = alive

    game["siren_timer"] = game["siren_timer"] - dt
    if len(game["cops"]) > 0 and game["siren_timer"] < 0:
        game["siren_timer"] = 0.4
        if int(game["time"] * 2.5) % 2 == 0:
            sound.play("siren1")
        else:
            sound.play("siren2")


def update_bullets(dt):
    p = game["player"]
    for b in game["bullets"]:
        b["x"] = b["x"] + b["vx"] * dt
        b["y"] = b["y"] + b["vy"] * dt
        b["life"] = b["life"] - dt
        if world.is_wall(b["x"], b["y"], 0):
            b["life"] = 0
            continue
        if b["mine"]:

            for npc in game["npcs"]:
                if npc["dead"] == False and world.distance(npc["x"], npc["y"], b["x"], b["y"]) < 11:
                    hurt_npc(npc, b["damage"])
                    b["life"] = 0
                    break
            if b["life"] > 0:
                for cop in game["cops"]:
                    if cop["dead"] == False and world.distance(cop["x"], cop["y"], b["x"], b["y"]) < 11:
                        hurt_cop(cop, b["damage"])
                        b["life"] = 0
                        break
        else:

            if p["car"] is not None:
                hit_size = 18
            else:
                hit_size = 11
            if game["mode"] == "play" and world.distance(p["x"], p["y"], b["x"], b["y"]) < hit_size:
                hurt_player(b["damage"])
                b["life"] = 0

    alive = []
    for b in game["bullets"]:
        if b["life"] > 0:
            alive.append(b)
    game["bullets"] = alive


def update(dt):
    game["time"] = game["time"] + dt
    game["crime_timer"] = game["crime_timer"] + dt
    game["shoot_timer"] = game["shoot_timer"] - dt
    game["save_timer"] = game["save_timer"] + dt
    game["message_timer"] = game["message_timer"] - dt


    if game["crime_timer"] > 6:
        game["wanted"] = game["wanted"] - levels[game["level"]]["decay"] * dt
        if game["wanted"] < 0:
            game["wanted"] = 0


    if game["save_timer"] > 30:
        game["save_timer"] = 0
        save_game(False)

    update_player(dt)
    update_cars(dt)
    update_npcs(dt)
    update_cops(dt)
    update_bullets(dt)


    alive = []
    for t in game["texts"]:
        t["time"] = t["time"] - dt
        t["y"] = t["y"] - 30 * dt
        if t["time"] > 0:
            alive.append(t)
    game["texts"] = alive
