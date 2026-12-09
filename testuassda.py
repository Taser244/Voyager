import curses
import time
import random
import math
import weapon_data

player = {
    "x": 5,
    "y": 12,
    "hp": 20,
    "weapon": "revolver"
}
enemies = []

weapons_data = {
    "revolver": {
        "dmg": 5,
        "ammo_cap": 6,
        "rpm": 250,
        "reload_rate": 15
    }
}

MAX_LOGS = 10
logs = []


def add_log(message):
    """Добавить событие в лог (хранится не более MAX_LOGS записей)."""
    logs.append(message)
    if len(logs) > MAX_LOGS:
        logs.pop(0)


def create_menu(menu_win, title, options, draw_callback=None):
    selected = 0

    while True:
        menu_win.clear()
        menu_win.box()
        menu_win.addstr(1, 2, title)

        for i, option in enumerate(options):
            if i == selected:
                menu_win.addstr(3 + i, 2, option, curses.A_REVERSE)
            else:
                menu_win.addstr(3 + i, 2, option)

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
        enemy = {
            "name": i,
            "pos_x": random.randint(1, height),
            "pos_y": random.randint(1, width),
            "distance_to_player": 1,
            "hp": 10,
        }
        enemies.append(enemy)
        add_log(f"Появился враг {i} (HP: {enemy['hp']})")


def distance_player(enemy):
    enemy_pos = [enemy['pos_x'], enemy['pos_y']]
    player_pos = [player['x'], player['y']]
    return math.dist(enemy_pos, player_pos)


def enemy_turn(enemy):
    # мёртвые враги не ходят
    if enemy["hp"] <= 0:
        return

    # пометка: координаты игрока - координаты противника = вектор направления к игроку для движения
    enemy["distance_to_player"] = distance_player(enemy)

    if enemy["distance_to_player"] < 4.0:
        enemy['pos_x'] -= (player['x'] - enemy['pos_x']) // 3
        enemy['pos_y'] -= (player['y'] - enemy['pos_y']) // 3
    else:
        enemy['pos_x'] += (player['x'] - enemy['pos_x']) // 3
        enemy['pos_y'] += (player['y'] - enemy['pos_y']) // 3


def update_enemies():
    """Безопасно удаляет убитых врагов и логирует их смерть."""
    global enemies
    alive = []
    for enemy in enemies:
        if enemy["hp"] > 0:
            alive.append(enemy)
        else:
            add_log(f"Враг {enemy['name']} уничтожен!")
    enemies = alive


# ---------- Отрисовка ----------

def draw_battle_screen(battle_screen, height, width):
    battle_screen.clear()
    battle_screen.box()

    for y in range(1, height):
        for x in range(1, width, 2):
            battle_screen.addch(y, x, '.')

    battle_screen.addch(player["x"], player["y"], "P")

    for enemy in enemies:
        battle_screen.addch(enemy["pos_x"], enemy["pos_y"], "E")


def draw_logs(log_border, log_screen):
    log_border.clear()
    log_border.box()
    log_screen.clear()

    for i, item in enumerate(logs):
        text = ("* " + item)[:48]
        log_screen.addstr(i, 0, text)


def draw_player_panel(player_border, player_screen):
    player_border.clear()
    player_border.box()
    player_screen.clear()
    # Здесь можно было бы отрисовать HP/оружие, но сохраняем исходное поведение.


def refresh_windows(
    battle_screen,
    control_screen,
    log_border,
    log_screen,
    player_border,
    player_screen,
):
    control_screen.refresh()
    battle_screen.refresh()
    log_border.refresh()
    log_screen.refresh()
    player_border.refresh()
    player_screen.refresh()


# ---------- Действия игрока ----------

def handle_move(control_screen, height, width):
    direction = create_menu(
        control_screen,
        "Двигаться на...",
        ["Север", "Юг", "Запад", "Восток"]
    )
    distance = create_menu(
        control_screen,
        "Дистанция",
        ["100 метров", "200 метров", "300 метров"]
    )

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


def handle_attack(control_screen):
    if not enemies:
        add_log("Нет доступных целей для атаки")
        return

    attack = create_menu(
        control_screen,
        "Атака",
        ["Обычная очередь", "Прицельный выстрел"]
    )
    options = [f"Враг {e['name']}" for e in enemies]
    target = create_menu(control_screen, "Выбор цели", options)
    target_name = int(target.split()[-1])

    if attack == "Обычная очередь":
        for enemy in enemies:
            if enemy["name"] == target_name:
                local_distance = enemy["distance_to_player"]
                # print(round(local_distance * 100))  # убрано, чтобы не ломать curses

        balistics = weapon_data.calculate_ballistics(
            mass_g=weapon_data.player_gun_stats["mass"],
            velocity_mps=weapon_data.player_gun_stats['muzzle_velocity'],
            bc=weapon_data.player_gun_stats['ballistic_coefficient'],
            target_distance_m=round(local_distance * 100)
        )
        pen = weapon_data.calculate_pen(balistics, armor=2)

        if pen == True:
            dmg = (
                weapons_data[player['weapon']]['dmg']
                * math.floor(weapons_data[player['weapon']]['rpm'] / 100)
            )

            for enemy in enemies:
                if enemy["name"] == target_name:
                    enemy["hp"] -= dmg
                    add_log(
                        f"Атака по {target_name}! "
                        f"Нанесено {dmg} урона, HP цели: {max(enemy['hp'], 0)}"
                    )
                    break
        else:
            add_log("Пуля не пробила броню!")

    # сразу удаляем убитых, чтобы они не ходили в этот же ход
    update_enemies()


# ---------- Основной цикл ----------

def main(stdscr):
    global logs

    # памятка: (высота окна, ширина окна, отступ СВЕРХУ, отступ СЛЕВА)
    height, width = 12, 25

    battle_screen = curses.newwin(height + 1, width, 2, 2)
    control_screen = curses.newwin(height + 1, width, 2, width + 2)
    log_border = curses.newwin(height, width * 2, height + 3, 2)
    log_screen = log_border.derwin(10, 48, 1, 1)
    player_border = curses.newwin((height * 2) + 1, width + 5, 2, (width * 2) + 2)
    player_screen = player_border.derwin((height * 2) - 1, width + 3, 1, 1)

    curses.curs_set(0)
    control_screen.keypad(True)

    add_log("=== Начало боя ===")
    create_enemy(2, height - 1, width - 1)

    while True:
        draw_battle_screen(battle_screen, height, width)
        draw_logs(log_border, log_screen)
        draw_player_panel(player_border, player_screen)
        refresh_windows(
            battle_screen,
            control_screen,
            log_border,
            log_screen,
            player_border,
            player_screen,
        )

        update_enemies()
        for enemy in enemies:
            enemy_turn(enemy)

        choice = create_menu(control_screen, "WAR", ["Двигаться", "Атаковать", "Ждать"])

        if choice == "Двигаться":
            handle_move(control_screen, height, width)
        elif choice == "Атаковать":
            handle_attack(control_screen)

        for enemy in enemies:
            enemy_turn(enemy)


def battle_state():
    state = main
    while True:
        state = state()


curses.wrapper(main)