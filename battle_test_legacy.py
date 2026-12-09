# СТАРАЯ ВЕРСИЯ БЕЗ СОСТОЯНИЙ, АКТУАЛ В battle_state.py
# СТАРАЯ ВЕРСИЯ БЕЗ СОСТОЯНИЙ, АКТУАЛ В battle_state.py
# СТАРАЯ ВЕРСИЯ БЕЗ СОСТОЯНИЙ, АКТУАЛ В battle_state.py
# СТАРАЯ ВЕРСИЯ БЕЗ СОСТОЯНИЙ, АКТУАЛ В battle_state.py
# СТАРАЯ ВЕРСИЯ БЕЗ СОСТОЯНИЙ, АКТУАЛ В battle_state.py

import curses
import time
import random
import math
import weapon_data
import weapons_database as data
import medical_system
import npc_generator as npc


player = {
    "x": 5, 
    "y": 12,
    'hp': 20,
    "weapon": "AR-20"
    }

enemies = {}
player_gun = player["weapon"]
player_gun_stats = {'name': player_gun} | data.weapons_data[player_gun] | data.caliber_data[data.weapons_data[player_gun]["caliber"]]

MAX_LOGS = 23
logs = []

turn = 1

accuracy_dict = {
    "very_small": 30,
    "small": 40,
    "medium": 60,
    "big": 80
}

def calculate_accuracy(target_name, body_part, additional_accuracy=0):
    body = enemies[target_name]["body"]
    size = body[body_part[0]][body_part[1]].get("size", body[body_part[0]].get("size"))
    chance = random.randint(1, 100) - additional_accuracy
    print(chance)
    if chance <= accuracy_dict[size]:
        return True
    else:
        return False


def add_log(message):
    """Добавить событие в лог (хранится не более MAX_LOGS записей)."""
    logs.append(message)
    if len(logs) > MAX_LOGS:
        logs.pop(0)


def create_menu(menu_win, title, options, draw_callback=None):
    selected = 0

    while True:
        menu_win.clear()
        

        menu_win.addstr(0, 2, title)

        for i, option in enumerate(options):
            if i == selected:
                menu_win.addstr(2 + i, 1, option, curses.A_REVERSE)
            else:
                menu_win.addstr(2 + i, 1, option)

        if draw_callback:
            draw_callback()

        menu_win.refresh()

        key = menu_win.getch()

        if key == curses.KEY_UP:
            selected = (selected - 1) % len(options)

        elif key == curses.KEY_DOWN:
            selected = (selected + 1) % len(options)

        elif key in (10, 13, curses.KEY_ENTER):
            return options[selected]

def create_enemy(enemy_number, height, width):
    global enemies
    for i in range(int(enemy_number)):
        data = npc.get_npc()
        enemy = {
            "name": data["name"],
            "pos_x": random.randint(1, height),
            "pos_y": random.randint(1, width),
            "distance_to_player": 1,
            "body": medical_system.generate_body_human(),
            "body_armor": None
        }
        enemies[enemy["name"]] = enemy
        add_log(f"Появился {enemy["name"]}")

def distance_player(enemy):
    enemy_pos = [enemy['pos_x'], enemy['pos_y']]
    player_pos = [player['x'], player['y']]
    distance_to_player = math.dist(enemy_pos, player_pos)
    return distance_to_player

def enemy_turn(enemy):
    enemy = enemies[enemy]
    # мёртвые враги не ходят

    # пометка: координаты игрока - координаты противника = вектор направления к игроку для движения
    enemy["distance_to_player"] = distance_player(enemy)
    if enemy["distance_to_player"] < 3.0:
        enemy['pos_x'] -= (player['x'] - enemy['pos_x']) // 4
        enemy['pos_y'] -= (player['y'] - enemy['pos_y']) // 4
    else:
        enemy['pos_x'] += (player['x'] - enemy['pos_x']) // 4
        enemy['pos_y'] += (player['y'] - enemy['pos_y']) // 4


def update_enemies():
    """Безопасно удаляет убитых врагов и логирует их смерть."""
    global enemies
    alive = {}
    for i in enemies:
        enemies[i]["body"] = medical_system.update_body(enemies[i]["body"])
        #print(enemies[i]["body"]["blood"])
        if enemies[i]["body"]["status"] == "alive":
            alive[i] = enemies[i]
        elif enemies[i]["body"]["status"] == "unconscious":
            add_log(f"Враг {enemies[i]['name']}, потерял сознание.")
        else:
            add_log(f"Враг {enemies[i]['name']} убит.")
    enemies = alive


def player_info(screen):
    screen.clear()

    max_ammo = player_gun_stats["max_ammo"]

    screen.addstr(0, 1, f"0. Текущий ход: {turn}")
    screen.addstr(1, 1, f"1. Текущее оружие: {player_gun_stats["name"]}")
    screen.addstr(2, 1, f"2. Боезапас: {player_gun_stats["ammo_cap"]} / {max_ammo}")

    screen.refresh()

# ТИПЫ АТАК
def normal_burst(target, target_name, target_list):
    normal_recoil = -15
    for _ in range(round(player_gun_stats["rpm"] / 200)):
        accuraccy = calculate_accuracy(target_name, target_list, additional_accuracy=-normal_recoil)
        normal_recoil += -player_gun_stats["recoil"]
        print(normal_recoil)
        if accuraccy == True:
            local_distance = enemies[target_name]["distance_to_player"]
            pen = weapon_data.shot(player_gun_stats, 1, local_distance*10)
            #print(pen)
            if pen[0] == True:
                dmg = pen[1]
                enemies[target_name]['body'] = medical_system.add_wounds(dmg, enemies[target_name]['body'], target_list)
                add_log(f"Атака по {target}! "f"Нанесено {dmg} урона, повреждение {target_list}")
            else:
                add_log(f"Пуля не пробила броню!")
        else:
            add_log(f"Пуля промазала по {target_list}")
        player_gun_stats["ammo_cap"] -= 1

def precision_shot(target, target_name, target_list):
    accuraccy = calculate_accuracy(target_name, target_list, additional_accuracy=40)
    if accuraccy == True:
        local_distance = enemies[target_name]["distance_to_player"]
        pen = weapon_data.shot(player_gun_stats, 1, local_distance*10)
        if pen[0] == True:
            dmg = pen[1]
            enemies[target_name]['body'] = medical_system.add_wounds(dmg, enemies[target_name]['body'], target_list)
            add_log(f"Атака по {target}! "f"Нанесено {dmg} урона, повреждение {target_list}")
        else:
            add_log(f"Пуля не пробила броню!")
    else:
        add_log(f"Пуля промазала по {target_list}")
    player_gun_stats["ammo_cap"] -= 1

# ОСНОВНАЯ ФУНКЦИЯ
def main(stdscr):
    global active_enemies, logs, turn

    # памятка: (высота окна, ширина окна, отступ СВЕРХУ, отступ СЛЕВА)

    height, width = 12, 25
    battle_screen = curses.newwin(height + 1, width, 2, 2)

    control_border = curses.newwin(height + 1, width, 2, width + 2)
    control_screen = control_border.derwin(height - 1, width - 2, 1, 1)

    log_border = curses.newwin((height * 2) + 1, width * 2 + 16, 2, (width * 2) + 2)
    log_screen = log_border.derwin((height * 2) - 1, width * 2 + 14, 1, 1)
    
    player_border = curses.newwin(height, width * 2, height + 3, 2)
    player_screen = player_border.derwin(10, 48, 1, 1)
    
    curses.curs_set(0)
    control_screen.keypad(True)

    add_log("=== Начало боя ===")
    create_enemy(2, height - 1, width - 1)

    while True:
        control_border.clear()
        control_border.box()

        battle_screen.clear()
        battle_screen.box()

        control_screen.clear()
        
        
        log_border.clear()
        log_border.box()

        log_screen.clear()

        player_border.clear()
        player_border.box()

        for y in range(1, height):
            for x in range(1, width, 2):
                battle_screen.addch(y, x, '.')

        battle_screen.addch(player["x"], player["y"], "P")
        for enemy in enemies:
            battle_screen.addch(enemies[enemy]["pos_x"], enemies[enemy]["pos_y"], "E")

        for i, item in enumerate(logs):
            text = ("* " + item)[:98]
            log_screen.addstr(i, 0, text)

        player_info(player_screen)

        battle_screen.addstr(0, 2, "ПОЛЕ БОЯ")
        log_border.addstr(0, 2, "ТРАНСЛЯЦИЯ")
        control_border.addstr(0, 2, "ДЕЙСТВИЯ")
        player_border.addstr(0, 2, "ОПЕРАТИВНИК")

        control_screen.refresh()
        control_border.refresh()
        battle_screen.refresh()
        log_border.refresh()
        log_screen.refresh()
        player_border.refresh()
        

        update_enemies()

        choice = create_menu(control_screen, "", ["Двигаться", "Атаковать", "Ждать"])

        if choice == "Двигаться":
            direction = create_menu(control_screen, "Двигаться на...",["Север", "Юг", "Запад", "Восток"])
            distance = create_menu(control_screen, "Дистанция",["100 метров", "200 метров", "300 метров"])

            steps = {
                "100 метров": 1,
                "200 метров": 2,
                "300 метров": 3
            }[distance]

            if direction == "Север":
                player["x"] -= steps
            elif direction == "Юг":
                player["x"] += steps
            elif direction == "Запад":
                player["y"] -= steps
            elif direction == "Восток":
                player["y"] += steps

            player["x"] = max(1, min(height - 1, player["x"]))
            player["y"] = max(1, min(width - 2, player["y"]))

            add_log(f"Игрок двинулся {direction} на {steps} кл.")

        if choice == "Атаковать":
            if not enemies:
                add_log("Нет доступных целей для атаки")
            else:
                attack = create_menu(control_screen ,"Атака", ["Обычная очередь", "Прицельный выстрел"])
                options = [e for e in enemies]
                options.append("Назад...")

                target = create_menu(control_screen, "Выбор цели", options)
                
                target_name = enemies[target]["name"]
                battle_screen.addch(enemies[target]["pos_x"], enemies[target]["pos_y"], "E", curses.A_BLINK)
                battle_screen.refresh()
                
                #два фильтра чтобы исключить все лишние ключи словарей тела
                limbs = []
                for i in list(enemies[target_name]['body'].keys()):
                    if i == "blood" or i == "pain_level" or i == "status" or i == "normal_blood_level":
                        continue
                    else:
                        limbs.append(i)

                target_zone = create_menu(control_screen, target, limbs)

                sub_limbs = []
                for i in list(enemies[target_name]['body'][target_zone].keys()):
                    if i == "size":
                        continue
                    else:
                        sub_limbs.append(i)

                target_zone_limb = create_menu(control_screen, target_zone, sub_limbs)
                target_list = [target_zone, target_zone_limb]
                
                if attack == "Обычная очередь":
                    normal_burst(target, target_name, target_list)
                elif attack == "Прицельный выстрел":
                    precision_shot(target, target_name, target_list)

                # сразу удаляем убитых, чтобы они не ходили в этот же ход
                update_enemies()
                turn += 1

        for enemy in enemies:
            enemy_turn(enemy)


def battle_state():
    state = main
    while True:
        state = state()


curses.wrapper(main)