import curses
import time
import random
import math
import weapon_data
import weapons_database as data
import medical_system
import npc_generator as npc
import time

player = {}
entities = {}

desc = {
    "Прицельный выстрел": {"text": "Совершите одиночный выстрел с дополнительной точностью", "price": "1 атака + 1 действие"
    },
}

def init_player():
    player["name"] = "Игрок"
    player["x"] = 5
    player["y"] = 12
    player["weapon"] = "Marlin 1895 SBL"
    player["weapon"] = get_weapon_stats(player["weapon"])
    player["body"] = medical_system.generate_body_human()
    entities[player["name"]] = player


distance_normalize = 15

def get_weapon_stats(weapon):
    return {'name': weapon} | data.weapons_data[weapon] | data.caliber_data[data.weapons_data[weapon]["caliber"]]

init_player()

MAX_LOGS = 23
logs = []

map_data = []

turn = 1

class Turn_points:
    def __init__(self):
        self.attack_points = 1
        self.action_points = 2
        self.walk_points = 3

    def reset_points(self):
        self.attack_points = 1
        self.action_points = 2
        self.walk_points = 3

turn_points = Turn_points()

accuracy_dict = {
    "very_small": 30,
    "small": 40,
    "medium": 60,
    "big": 80
}

# Насколько сильно падает точность за "одну сверх-эффективную дальность" (в %).
# При distance == 2 * effective_range штраф равен DISTANCE_FALLOFF процентов.
DISTANCE_FALLOFF = 60


def distance_between(a_name, b_name):
    """Евклидово расстояние между двумя сущностями в клетках."""
    a = entities[a_name]
    b = entities[b_name]
    # У всех сущностей координаты хранятся единообразно в x (строка) / y (колонка),
    # для врагов это pos_x / pos_y — нормализуем в (x, y).
    ax = a.get("x", a.get("pos_x"))
    ay = a.get("y", a.get("pos_y"))
    bx = b.get("x", b.get("pos_x"))
    by = b.get("y", b.get("pos_y"))
    return math.dist((ax, ay), (bx, by))


# расчет точности. Базовый шанс зависит от размера зоны, далее — бонус/штраф прицеливания и штраф за дистанцию.
def calculate_hit_chance(target, body_part, shooter, additional_accuracy=0):
    body = entities[target]["body"]
    size = body[body_part[0]][body_part[1]].get("size", body[body_part[0]].get("size"))

    base = accuracy_dict[size]

    weapon = entities[shooter]["weapon"]
    distance_cells = distance_between(shooter, target)
    distance_meters = distance_cells * distance_normalize
    effective_range = weapon.get("effective_range", 100)

    # Штраф появляется только за пределами эффективной дальности.
    if distance_meters > effective_range:
        overshoot = distance_meters - effective_range
        distance_penalty = (overshoot / effective_range) * DISTANCE_FALLOFF
    else:
        distance_penalty = 0

    chance = base + additional_accuracy - distance_penalty
    return max(5, min(95, chance))


def calculate_accuracy(target, body_part, shooter, additional_accuracy=0):
    chance = calculate_hit_chance(target, body_part, shooter, additional_accuracy)
    return random.randint(1, 100) <= chance


def add_log(message):
    """Добавить событие в лог (хранится не более MAX_LOGS записей)."""
    logs.append(message)
    if len(logs) > MAX_LOGS:
        logs.pop(0)


def is_alive(entity_name):
    """Жива ли сущность. Отсутствующая сущность считается мёртвой."""
    if entity_name not in entities:
        return False
    return entities[entity_name]["body"]["status"] == "alive"


def is_game_over():
    """Правда, если игрок мёртв/без сознания или все враги повержены."""
    # Поражение: игрок не активен.
    if not is_alive(player["name"]):
        return True
    # Победа: нет активных врагов.
    return not any(
        name != player["name"] and is_alive(name)
        for name in entities
    )


def build_field():
    """
    Чистое (без curses) представление поля боя.

    Возвращает сетку высотой x шириной из battle_ui, где:
      - ' ' — пустая клетка
      - 'L' — препятствие (стена)
      - 'P' / 'E' — позиции игрока и врагов.

    Координаты хранятся строкой x колонка: field[row][col].
    Для сущностей используются их поля x (строка) и y (колонка),
    аналогично тому, как это делает generate_map().
    """
    height, width = battle_ui["height"], battle_ui["width"]

    field = [[' ' for _ in range(width)] for _ in range(height)]

    # Препятствия ('L') — map_data записывается как [y=строка, x=колонка].
    for coord in map_data:
        row, col = coord[0], coord[1]
        if 0 <= row < height and 0 <= col < width:
            field[row][col] = 'L'

    # Игрок.
    pr, pc = player["x"], player["y"]
    if 0 <= pr < height and 0 <= pc < width:
        field[pr][pc] = 'P'

    # Враги.
    for name in entities:
        if name == player["name"]:
            continue
        er, ec = entities[name]["pos_x"], entities[name]["pos_y"]
        if 0 <= er < height and 0 <= ec < width:
            field[er][ec] = 'E'

    return field


def player_sees(target_name):
    """
    Видит ли игрок цель с текущей позиции (по прямой, без укрытий).

    Видимость считается симметричной с точки зрения игрока: если игрок
    видит врага, то и враг видит игрока (общая видимость от лица игрока).
    """
    if target_name == player["name"]:
        return True
    if target_name not in entities:
        return False

    field = build_field()

    height, width = battle_ui["height"], battle_ui["width"]
    pr, pc = player["x"], player["y"]
    tr, tc = entities[target_name]["pos_x"], entities[target_name]["pos_y"]

    # Границы.
    if not (0 <= pr < height and 0 <= pc < width):
        return False
    if not (0 <= tr < height and 0 <= tc < width):
        return False

    # Быстрый Брезенхэм: идём от игрока к цели по клеткам.
    # Любая промежуточная клетка со 'L' блокирует обзор.
    r, c = pr, pc
    dr = tr - pr
    dc = tc - pc

    steps = max(abs(dr), abs(dc))
    if steps == 0:
        return True

    for i in range(1, steps + 1):
        r = pr + round(dr * i / steps)
        c = pc + round(dc * i / steps)
        if (r, c) == (tr, tc):
            break
        if field[r][c] == 'L':
            return False

    return True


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
            draw_callback(options[selected])

        menu_win.refresh()

        key = menu_win.getch()

        if key == curses.KEY_UP:
            selected = (selected - 1) % len(options)

        elif key == curses.KEY_DOWN:
            selected = (selected + 1) % len(options)

        elif key in (10, 13, curses.KEY_ENTER):
            return options[selected]

def create_enemy(enemy_number, height, width):
    global entities
    for i in range(int(enemy_number)):
        data = npc.get_enemy()
        enemy = {
            "name": data["name"],
            "pos_x": random.randint(1, height),
            "pos_y": random.randint(1, width),
            "distance_to_player": 0,
            "body": medical_system.generate_body_human(),
            "weapon": data["weapon"],
            "body_armor_names" : {
                "head": data["armor"]["head"][0],
                "thorax": data["armor"]["thorax"][0]
            },
            "body_armor": {
                "head": data["armor"]["head"][1],
                "thorax": data["armor"]["thorax"][1],
            }
        }
        entities[enemy["name"]] = enemy
        add_log(f"Появился {enemy['name']}")

def distance_player(enemy):
    enemy_pos = [enemy['pos_x'], enemy['pos_y']]
    player_pos = [player['x'], player['y']]
    distance_to_player = math.dist(enemy_pos, player_pos) * distance_normalize
    return distance_to_player

def enemy_turn(enemy):
    enemy = entities[enemy]
    # мёртвые враги не ходят
    if not is_alive(enemy["name"]):
        return
    # мёртвый/без сознания игрок не может быть целью
    if not is_alive(player["name"]):
        return
    # Видимость симметрична: если игрок не видит врага, враг не видит игрока.
    if not player_sees(enemy["name"]):
        return

    player_limbs = []
    player_sub_limbs = []

    # фильтр на удаление лишних ключей из тела
    for i in list(entities[player["name"]]["body"].keys()):
        if i in ("blood", "pain_level", "status", "normal_blood_level"):
            continue
        else:
            player_limbs.append(i)
    body_part = random.choice(player_limbs)

    # фильтр на удаление лишних ключей из тела
    for i in list(entities[player["name"]]["body"][body_part].keys()):
        if i == "size":
            continue
        else:
            player_sub_limbs.append(i)
    sub_bodypart = random.choice(player_sub_limbs)

    enemy_turns = Turn_points()
    enemy["distance_to_player"] = distance_player(enemy)
    player["distance_to_player"] = enemy["distance_to_player"]

    for i in range(enemy_turns.attack_points):
        precision_shot(player["name"], [body_part, sub_bodypart], enemy["name"])
        add_log(f"{enemy["name"]} выстрелил из {enemy['weapon']["name"]} в {[body_part, sub_bodypart]}")
    for i in range(enemy_turns.action_points):
        pass
    for i in range(enemy_turns.walk_points):
        pass

    # пометка: координаты игрока - координаты противника = вектор направления к игроку для движения
    # дистанция ближнего боя в метрах: если ближе — враг отступает, иначе подходит.
    melee_distance = 3.0 * distance_normalize
    if enemy["distance_to_player"] < melee_distance:
        enemy['pos_x'] -= (player['x'] - enemy['pos_x']) // 3
        enemy['pos_y'] -= (player['y'] - enemy['pos_y']) // 3
    else:
        enemy['pos_x'] += (player['x'] - enemy['pos_x']) // 3
        enemy['pos_y'] += (player['y'] - enemy['pos_y']) // 3

    #print(enemy["name"], enemy["weapon"]["name"], enemy["weapon"]["ammo_cap"])


def update_enemies():
    #Безопасно удаляет убитых врагов и логирует их смерть. СДЕЛАТЬ - НА МЕСТЕ СМЕРТИ/ПОТЕРИ СОЗНАНИЯ СТАВИТЬ УНИКАЛЬНЫЙ СИМВОЛ
    global entities

    alive = {}

    for i in entities:
        entities[i]["body"] = medical_system.update_body(entities[i]["body"])
        #print(entities[i]["body"]["blood"])
        if entities[i]["body"]["status"] == "alive":
            alive[i] = entities[i]
        elif entities[i]["body"]["status"] == "unconscious":
            add_log(f"{entities[i]['name']}, потерял сознание.")
        else:
            add_log(f"{entities[i]['name']} убит.")

    # Игрок тоже проходит обработку: его нельзя удалять из сущностей,
    # иначе последующие обращения к entities[player["name"]] упадут.
    if player["name"] in entities:
        alive[player["name"]] = entities[player["name"]]

    entities = alive


def player_info(screen):
    global turn_points

    screen.clear()

    max_ammo = player["weapon"]["max_ammo"]

    screen.addstr(0, 1, f"0. Текущий ход: {turn}")
    screen.addstr(1, 1, f"1. Текущее оружие: {player["weapon"]['name']} | {player["weapon"]["caliber"]}")
    screen.addstr(2, 1, f"2. Боезапас: {player["weapon"]['ammo_cap']} / {max_ammo}")
    screen.addstr(3, 1, f"3. Осталось очков:")
    screen.addstr(4, 1, f"Атаки - {turn_points.attack_points}")
    screen.addstr(5, 1, f"Действий - {turn_points.action_points}")
    screen.addstr(6, 1, f"Движения - {turn_points.walk_points}")

    screen.refresh()

#стандартная обработка одного выстрела для большинства оружия

def shoot(target, target_list, shooter, additional_accuracy=0):
    shooter_weapon = entities[shooter]["weapon"]

    accuracy = calculate_accuracy(target, target_list, shooter, additional_accuracy=additional_accuracy)
    if not accuracy:
        return {"hit": False, "penned": False, "damage": 0}

    armor = get_armor(target, target_list)
    local_distance = entities[target]["distance_to_player"]

    penetration = weapon_data.shot(shooter_weapon, armor["thickness"], local_distance, armor["angle"])
    if penetration[0]:
        damage = penetration[1]
        entities[target]["body"] = medical_system.add_wounds(damage, entities[target]["body"], target_list)
        #add_log(f"Атака по {target}! "f"Нанесено {damage} урона, повреждение в {target_list}")

        return {"hit": True, "penned": True, "damage": damage}

    return {"hit": True, "penned": False, "damage": 0}

def get_armor(target, target_list):
    armor = {}
    if "body_armor" in entities[target]:
        if target_list[0] in entities[target]["body_armor"]:
            armor["thickness"] = entities[target]["body_armor"][target_list[0]][0]
            armor["angle"] = entities[target]["body_armor"][target_list[0]][1]
            return armor

    armor["thickness"] = 0
    armor["angle"] = 0
    return armor

# ТИПЫ АТАК
def normal_burst(target, target_list, shooter=player["name"]):
    weapon = entities[shooter]["weapon"]
    recoil = -5

    for _ in range(weapon["tags"]["burst_fire"]):
        if weapon["ammo_cap"] <= 0:
            add_log("Нет патронов!")
            break
        if not is_alive(target):
            break

        shoot(target, target_list, shooter, additional_accuracy=recoil)

        recoil -= weapon["recoil"]
        weapon["ammo_cap"] -= 1

def precision_shot(target, target_list, shooter=player["name"]):
    weapon = entities[shooter]["weapon"]

    if weapon["ammo_cap"] <= 0:
        add_log("Нет патронов!")
        return

    result = shoot(target, target_list, shooter,additional_accuracy=40)
    if result["hit"]:
        if result["penned"]:
            add_log(f"Попадание в {target_list}, нанесено {result["damage"]}")
        else:
            add_log(f"Пуля не пробила броню")
    else:
        add_log(f"Промах!")

    weapon["ammo_cap"] -= 1
    render()

def full_auto(target, target_list, shooter=player["name"]):
    weapon = entities[shooter]["weapon"]

    recoil = -35
    shots = round(weapon["rpm"] / 100)

    hit_counter = 0
    pen_counter = {"penned": 0, "not_penned": 0}
    dmg_counter = 0

    for _ in range(shots):
        if weapon["ammo_cap"] <= 0:
            add_log("Нет патронов!")
            break
        if not is_alive(target):
            break

        result = shoot(target, target_list, shooter, additional_accuracy=recoil)

        recoil -= weapon["recoil"]
        weapon["ammo_cap"] -= 1

        if result["hit"]:
            hit_counter += 1

        if result["penned"]:
            pen_counter["penned"] += 1
            dmg_counter += result["damage"]

        elif result["hit"]:
            pen_counter["not_penned"] += 1

    hit_log = (f"{hit_counter} попаданий из {shots} "f"выстрелов по {target}")
    pen_log = (f"Из них {pen_counter['penned']} добралось до тела, "f"{pen_counter['not_penned']} оставила броня")
    dmg_log = (f"Суммарно нанесено {dmg_counter} "f"повреждений в {target_list}")

    for log in [hit_log, pen_log, dmg_log]:
        add_log(log)
        render()
        time.sleep(0.4)

def shotgun_single_shot(target, target_list, shooter=player["name"]):
    weapon = entities[shooter]["weapon"]
    hit_counter = 0
    pen_counter = {"penned": 0, "not_penned": 0}
    dmg_counter = 0

    for _ in range(weapon["pellet_amount"]):
        if weapon["ammo_cap"] <= 0:
            add_log("Нет патронов!")
            break
        if not is_alive(target):
            break

        result = shoot(target, target_list, shooter)
        if result["hit"]:
            hit_counter += 1

        if result["penned"]:
            pen_counter["penned"] += 1
            dmg_counter += result["damage"]

        elif result["hit"]:
            pen_counter["not_penned"] += 1

    weapon["ammo_cap"] -= 1

    hit_log = (f"{hit_counter} из {weapon["pellet_amount"]} снарядов попало в цель")
    pen_log = (f"Из них {pen_counter['penned']} добралось до тела, "f"{pen_counter['not_penned']} оставила броня")
    dmg_log = (f"Суммарно нанесено {dmg_counter} "f"повреждений в {target_list}")

    for log in [hit_log, pen_log, dmg_log]:
        add_log(log)
        render()
        time.sleep(0.4)

def generate_map():
    global map_data

    height, width = battle_ui["height"], battle_ui["width"]
    battle_screen = battle_ui["battle_screen"]

    field = [[' ' for _ in range(width)] for _ in range(height)]

    for y in range(1, height):
        for x in range(1, width):
            battle_screen.addch(y, x, '.')
            field[y][x] = '.'

    if map_data == []:
        for y in range(1, height):
            for x in range(1, width):
                if random.random() < 0.1:
                    map_data.append([y, x])
                    battle_screen.addch(y, x, 'L')
                    field[y][x] = 'L'
    else:
        for i in range(len(map_data)):
            #print(map_data[i][0], map_data[i][1])
            battle_screen.addch(map_data[i][0], map_data[i][1], 'L')
            field[map_data[i][0]][map_data[i][1]] = 'L'

    battle_screen.addch(player["x"], player["y"], "P")
    field[player["x"]][player["y"]] = 'P'

    for enemy in entities:
        if enemy != player["name"]:
            ex = entities[enemy]["pos_x"]
            ey = entities[enemy]["pos_y"]

            battle_screen.addch(ex, ey, "E")
            field[ex][ey] = 'E'

    px = player["x"]
    py = player["y"]

    visible = calculate_visibility(field, py, px)

    for y in range(1, height):
        for x in range(1, width):
            if (x, y) in visible:
                char = field[y][x]
            else:
                char = ' '
            battle_screen.addch(y, x, char)


def line_of_sight(x0, y0, x1, y1, field):
    """
    Supercover Line of Sight.

    Проверяет все клетки, пересекаемые линией.
    Стена видима, но блокирует обзор за собой.
    """

    dx = x1 - x0
    dy = y1 - y0

    nx = abs(dx)
    ny = abs(dy)

    sx = 1 if dx > 0 else -1
    sy = 1 if dy > 0 else -1

    x, y = x0, y0
    ix = iy = 0

    while ix < nx or iy < ny:

        decision = (1 + 2 * ix) * ny - (1 + 2 * iy) * nx

        if decision == 0:
            # Линия проходит точно через угол клеток.
            # Проверяем обе соседние клетки.
            if field[y][x + sx] == 'L':
                return False

            if field[y + sy][x] == 'L':
                return False

            x += sx
            y += sy
            ix += 1
            iy += 1

        elif decision < 0:
            x += sx
            ix += 1

        else:
            y += sy
            iy += 1

        # Целевая клетка остается видимой.
        if (x, y) != (x1, y1) and field[y][x] == 'L':
            return False

    return True

def calculate_visibility(field, px, py):
    """Вычисляет видимые клетки."""
    VISION_RADIUS = 999
    height, width = battle_ui["height"], battle_ui["width"]

    visible = set()

    for y in range(height):
        for x in range(width):
            # Ограничиваем радиус видимости
            distance = math.sqrt((x - px) ** 2 + (y - py) ** 2)

            if distance > VISION_RADIUS:
                continue

            # Проверяем наличие прямой видимости
            if line_of_sight(px, py, x, y, field):
                visible.add((x, y))

    return visible

# ОСНОВНАЯ ФУНКЦИЯ И СИСТЕМА СОСТОЯНИЙ

battle_ui = {} # словарь всех окон чтобы функции брали что им нужно на месте из глобального словаря
battle_data = {} # поезд из переменных который будет определять чем, как и кого будут атаковать, раскрытие в execute_attack_state, там дополнительно написано

#Инициализация боя, возвращает первое состояние.
def main(stdscr):
    global active_enemies, logs, battle_ui, battle_data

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

    battle_ui = {
        "height": height,
        "width": width,
        "battle_screen": battle_screen,
        "control_screen": control_screen,
        "control_border": control_border,
        "log_border": log_border,
        "log_screen": log_screen,
        "player_border": player_border,
        "player_screen": player_screen,
                }
    battle_data = {}

    add_log("=== Начало боя ===")
    create_enemy(2, height - 1, width - 1)

    return render_state

#Отрисовка интерфейса и обновление состояния врагов
def render_state(stdscr):
    render()
    update_enemies()
    if is_game_over():
        return game_over_state
    return action_state

# костыль для обновления экрана без измененний, мне лень переписывать render_state пусть просто будет доп вызов функции чистого рендера
def render():
    height, width = battle_ui["height"], battle_ui["width"]

    battle_screen = battle_ui["battle_screen"]

    control_screen = battle_ui["control_screen"]
    control_border = battle_ui["control_border"]

    log_border = battle_ui["log_border"]
    log_screen = battle_ui["log_screen"]

    player_border = battle_ui["player_border"]
    player_screen = battle_ui["player_screen"]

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

    generate_map()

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

# выбор действия
def action_state(stdscr):
    global turn, turn_points
    render()
    choice = create_menu(battle_ui["control_screen"], f"Текущий ход: {turn}",["Атаковать", "Двигаться", "Действия", "Закончить ход"])

    if choice == "Атаковать":
        if turn_points.attack_points == 0:
            add_log(f"Недостаточно очков атаки.")
        else:
            return attack_state
    if choice == "Двигаться":
        if turn_points.walk_points == 0:
            add_log(f"Недостаточно очков движения.")
        else:
            return move_state
    if choice == "Действия":
        if turn_points.action_points == 0:
            add_log(f"Недостаточно очков действия")
        else:
            return acting_state
    if choice == "Закончить ход":
        return next_turn

    return action_state
    """
    return {
        "Атаковать": attack_state,
        "Двигаться": move_state,
        "Действия": acting_state,
        "Ждать": enemy_turn_state,
    }[choice]
    """


def acting_state(stdscr):
    render()

    battle_ui['log_screen'].refresh()
    choice = create_menu(battle_ui["control_screen"], "Действия", ["Осмотреть цель", "Перезарядка", "Смена оружия", "Назад"])
    return {
        "Осмотреть цель": examine_state,
        "Перезарядка": reload_state,
        "Смена оружия": weapon_swap_state,
        "Назад": action_state
    }[choice]

def reload_state(stdscr):
    global turn_points

    if "chamber" in player["weapon"]['tags']:
        if player["weapon"]["ammo_cap"] == player["weapon"]["max_ammo"] + 1:
            add_log(f"Магазин полон")
            return acting_state
    else:
        if player["weapon"]["ammo_cap"] == player["weapon"]["max_ammo"]:
            add_log(f"Магазин полон")
            return acting_state

    total_ammo = player["weapon"]["max_ammo"]
    if "chamber" in player["weapon"]['tags']:
        if player["weapon"]["ammo_cap"] > 0:
            total_ammo += 1
    player["weapon"]["ammo_cap"] = total_ammo

    turn_points.action_points -= 1

    render()
    return acting_state

def weapon_swap_state(stdscr):
    return acting_state

def examine_state(stdscr):
    global turn_points
    options = list(entities)
    options.append("Назад")

    choice = create_menu(battle_ui["control_screen"], "Осмотр", options)
    if choice != "Назад":
        add_log(f"{entities[choice]["name"]} держит в руках {entities[choice]['weapon']["name"]}. На его голове {entities[choice]["body_armor_names"]["head"]}, на груди {entities[choice]["body_armor_names"]["thorax"]}")
        turn_points.action_points -= 1
        render()
    return acting_state

# движение игрока
def move_state(stdscr):
    global turn_points

    control_screen = battle_ui["control_screen"]
    height, width = battle_ui["height"], battle_ui["width"]

    step_amount = []
    steps_distance = {}

    for i in range(1, turn_points.walk_points + 1):
        step_amount.append(f"{i * distance_normalize} метров")
        steps_distance[f"{i * distance_normalize} метров"] = i

    direction = create_menu(control_screen, "Двигаться на...",["Север", "Юг", "Запад", "Восток"])
    distance = create_menu(control_screen, "Дистанция", step_amount)

    steps = steps_distance[distance]

    movement = {"Север": (-steps, 0), "Юг": (steps, 0),"Запад": (0, -steps), "Восток": (0, steps),}
    dx, dy = movement[direction]

    turn_points.walk_points -= steps

    player["x"] += dx
    player["y"] += dy
    player["x"] = max(1, min(height - 1, player["x"]))
    player["y"] = max(1, min(width - 2, player["y"]))
    add_log(f"Игрок двинулся {direction} на {steps} кл.")

    return action_state

# выбор типа атаки
def attack_state(stdscr):

    def attack_descs(attack):
        player_screen = battle_ui["player_screen"]
        print(desc[attack])
        player_screen.clear()
        player_screen.addstr(0, 1, f"Описание: {desc[attack]["text"]}")
        player_screen.addstr(3, 1, f"Цена: {desc[attack]["price"]}")
        player_screen.refresh()

    if not entities:
        add_log("Нет доступных целей для атаки")
        return action_state
    attack_list = get_attacks()
    battle_data["attack"] = create_menu(battle_ui["control_screen"], "Атака", attack_list, attack_descs)

    return target_state

def get_attacks(shooter=player["name"]):
    attackss = []
    tags = entities[shooter]["weapon"]["tags"]
    for tag in tags:
        if tag in data.attacks:
            attackss.append(data.attacks[tag])
    return attackss

# выбор цели для атаки
def target_state(stdscr):
    options = [entity for entity in entities if entity != player["name"] and is_alive(entity) and player_sees(entity)]
    options.append("Назад...")

    if not options or options == ["Назад..."]:
        add_log("Нет целей в зоне видимости")
        return action_state

    target = create_menu(battle_ui["control_screen"], "Выбор цели", options)

    if target == "Назад...":
        return action_state

    battle_data["target"] = target
    battle_data["target"] = entities[target]["name"]

    battle_screen = battle_ui["battle_screen"]
    battle_screen.addch(
        entities[target]["pos_x"], entities[target]["pos_y"],
        "E", curses.A_BLINK
    )
    battle_screen.refresh()
    return body_part_state

# стейты для обработки основной и доп зоны атаки по телу врага
def body_part_state(stdscr):
    target = battle_data["target"]
    limbs = []

    # фильтр на удаление лишних ключей из тела
    for i in list(entities[target]["body"].keys()):
        if i in ("blood", "pain_level", "status", "normal_blood_level"):
            continue
        else:
            limbs.append(i)

    battle_data["target_zone"] = create_menu(battle_ui["control_screen"], battle_data["target"], limbs)
    return sub_body_part_state


def sub_body_part_state(stdscr):
    target = battle_data["target"]
    target_zone = battle_data["target_zone"]
    sub_limbs = []

    # фильтр на удаление лишних ключей из тела
    for i in list(entities[target]["body"][target_zone].keys()):
        if i == "size":
            continue
        else:
            sub_limbs.append(i)

    target_zone_limb = create_menu(battle_ui["control_screen"], target_zone, sub_limbs)
    battle_data["target_list"] = [target_zone, target_zone_limb]
    return execute_attack_state


# battle_data по сути конструктор который собирает данные из разных стейтов и раскрывается для обработки по противнику тут
# если у врагов появятся новые условия для атаки по ним, то нужно будет просто добавить в battle_data новую переменную которая будет получаться из нового стейта
# и потом раскрываться тут
def execute_attack_state(stdscr):
    global turn_points
    turn_points.attack_points -= 1

    target = battle_data["target"]
    target_list = battle_data["target_list"]
    attack = battle_data["attack"]

    if attack == "Обычная очередь":
        normal_burst(target, target_list)
    elif attack == "Прицельный выстрел":
        precision_shot(target, target_list)
    elif attack == "Полная очередь":
        full_auto(target, target_list)
    elif attack == "Выстрел (дробовик)":
        shotgun_single_shot(target, target_list)

    # Сразу удаляем убитых, чтобы они не ходили в этот же ход.
    update_enemies()

    return action_state


def enemy_turn_state(stdscr):
    for enemy in entities:
        if enemy != player["name"]:
            enemy_turn(enemy)
    update_enemies()
    if is_game_over():
        return game_over_state
    return render_state

def next_turn(stdscr):
    global turn, turn_points

    turn += 1
    turn_points.reset_points()

    return enemy_turn_state

def game_over_state(stdscr):
    render()

    if not is_alive(player["name"]):
        title = "ПОРАЖЕНИЕ"
        message = "Игрок мёртв или без сознания."
    else:
        title = "ПОБЕДА"
        message = "Все враги повержены."

    control_screen = battle_ui["control_screen"]
    control_screen.clear()
    control_screen.addstr(0, 2, title)
    control_screen.addstr(2, 2, message)
    control_screen.addstr(4, 2, "Нажмите любую клавишу...")
    control_screen.refresh()
    control_screen.getch()

    # Завершаем цикл состояний, возвращая None.
    return None

def battle_state(stdscr):
    global battle_data
    #Диспетчер состояний.
    state = main(stdscr)
    while state is not None:
        state = state(stdscr)


curses.wrapper(battle_state)
