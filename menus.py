
import sys
import pygame
from settings import *
import draw
import logic

buttons = []   


def add_button(rect, text, action, value="", active=False):
    mouse = pygame.mouse.get_pos()
    hover = rect.collidepoint(mouse)
    if active:
        color = ORANGE
    elif hover:
        color = (80, 88, 100)
    else:
        color = (60, 66, 76)
    pygame.draw.rect(draw.screen, color, rect, border_radius=5)
    if hover and active == False:
        pygame.draw.rect(draw.screen, ORANGE, rect, 2, border_radius=5)
    if active:
        text_color = (27, 18, 6)
    else:
        text_color = WHITE
    draw.draw_text(text, draw.font_medium, text_color, rect.centerx, rect.centery, "center")
    buttons.append({"rect": rect, "action": action, "value": value})


def click(pos):
    for b in buttons:
        if b["rect"].collidepoint(pos):
            do_action(b["action"], b["value"])
            return True
    return False


def do_action(action, value):
    if action == "weapon":
        game["weapon_choice"] = value
    elif action == "level":
        game["level_choice"] = value
    elif action == "new":
        logic.new_game(False)
    elif action == "continue":
        logic.new_game(True)
    elif action == "quit":
        pygame.quit()
        sys.exit()
    elif action == "resume":
        game["mode"] = "play"
    elif action == "save":
        logic.save_game(True)
    elif action == "menu":
        game["mode"] = "menu"
    elif action == "respawn":
        logic.respawn()


def draw_menu():
    cx = WIDTH // 2
    draw.screen.fill((20, 22, 26))
    draw.draw_text("GTA VII", draw.font_title, ORANGE, cx, 90, "center")
    draw.draw_text("Четка игра для крутых", draw.font_medium, (185, 180, 168), cx, 140, "center")

    draw.draw_text("Оружие", draw.font_medium, WHITE, cx, 190, "center")
    i = 0
    for key in weapons:
        rect = pygame.Rect(cx - 250 + i * 170, 215, 160, 42)
        add_button(rect, weapons[key]["name"], "weapon", key, game["weapon_choice"] == key)
        i = i + 1

    draw.draw_text("Сложность", draw.font_medium, WHITE, cx, 290, "center")
    i = 0
    for key in levels:
        rect = pygame.Rect(cx - 250 + i * 170, 315, 160, 42)
        add_button(rect, levels[key]["name"], "level", key, game["level_choice"] == key)
        i = i + 1

    add_button(pygame.Rect(cx - 170, 390, 340, 48), "Новая игра", "new", "", True)
    if logic.has_save():
        add_button(pygame.Rect(cx - 170, 450, 340, 48), "Продолжить сохранение", "continue")
    add_button(pygame.Rect(cx - 170, 510, 340, 48), "Выход", "quit")

    help_text = "WASD — движение · мышь — прицел, ЛКМ — стрельба · E — машина · F — ограбить · 1–3 — оружие · Esc — пауза · M — звук"
    draw.draw_text(help_text, draw.font_small, (185, 180, 168), cx, HEIGHT - 40, "center")


def draw_box(title, subtitle, count):

    draw.draw_panel(0, 0, WIDTH, HEIGHT, 170)
    cx = WIDTH // 2
    height = 120 + 62 * count
    pygame.draw.rect(draw.screen, (31, 34, 40), (cx - 200, 200, 400, height), border_radius=6)
    pygame.draw.rect(draw.screen, ORANGE, (cx - 200, 200, 400, height), 2, border_radius=6)
    draw.draw_text(title, draw.font_big, WHITE, cx, 235, "center")
    if subtitle != "":
        draw.draw_text(subtitle, draw.font_small, (185, 180, 168), cx, 265, "center")


def draw_pause():
    draw_box("Пауза", "", 3)
    cx = WIDTH // 2
    add_button(pygame.Rect(cx - 150, 290, 300, 48), "Продолжить", "resume", "", True)
    add_button(pygame.Rect(cx - 150, 352, 300, 48), "Сохранить игру", "save")
    add_button(pygame.Rect(cx - 150, 414, 300, 48), "В главное меню", "menu")


def draw_dead():
    draw_box("Вас убили", "Половина денег потеряна", 1)
    cx = WIDTH // 2
    add_button(pygame.Rect(cx - 150, 290, 300, 48), "Возродиться", "respawn", "", True)
