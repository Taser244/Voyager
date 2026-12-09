# -*- coding: utf-8 -*-
"""Главный модуль игры Voyager.

Существующие имена функций и основных переменных сохранены для совместимости
с остальными модулями проекта. Интерфейс рассчитан на curses и терминалы
разного размера.
"""

# модули питона
import curses
import json
import os
import re
import networkx as nx
from collections import Counter
import time
from textwrap import wrap
import inspect
import string
import math
import random
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

# модули игры
import galaxy_generator as gen
import system_generator as sys_gen
import space_station_gen as station_gen
import department_generator as d_g
import economy
import shuttles
import character_data as char_data
import player
import comms as c
import event_system as event
import debt_system
import black_market_generator as black_m_gen


poi_folder = "poi"
CHARACTERS_FOLDER = "characters"
SAVES_FOLDER = "saves"

# Настройки оформления. Словарь можно расширять, не затрагивая игровой код.
ui_settings = {
    "Цветной интерфейс": True,
    "Скорость текста": 0.008,
    "Подсказки": True,
}

main_menu = [
    "Новая игра",
    "Загрузка",
    "Настройки",
    "Об игре",
    "Выход",
]

gameplay_menu = [
    "Перемещение",
    "Система",
    "Корабль",
    "Персонаж",
    "Связь",
    "Сохранить игру",
    "В главное меню",
]

descriptions = {
    "Человек": "Самая распространенная раса в галактике.",
    "Дворф": "Низкорослые мастера с большой любовью к алкоголю.",
    "Слаймолюд": "Человекоподобное желе с удивительными навыками мимикрии.",
    "Дизор": "Сильные и гордые прямоходящие ящеры из дальних секторов.",
    "Афинт": "Птицеподобные странники из глубин космоса.",
    "Нахлант": "Высокие антропоморфные пчелы с огромной самоотдачей.",
    "Квалл": "Невысокие и стройные амфибии с куполообразными головами.",
}

desc_selected = 0
races = char_data.races


# ---------------------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ИНТЕРФЕЙСА
# ---------------------------------------------------------------------------

def _init_colors():
    """Включает цвета, если терминал их поддерживает."""
    if not ui_settings.get("Цветной интерфейс", True):
        return
    try:
        if curses.has_colors():
            curses.start_color()
            try:
                curses.use_default_colors()
            except curses.error:
                pass
            curses.init_pair(1, curses.COLOR_CYAN, -1)
            curses.init_pair(2, curses.COLOR_YELLOW, -1)
            curses.init_pair(3, curses.COLOR_GREEN, -1)
            curses.init_pair(4, curses.COLOR_RED, -1)
    except curses.error:
        # Некоторые терминалы объявляют поддержку curses, но не цветов.
        pass


def _safe_addstr(win, y, x, text, attr=0):
    """Безопасно выводит текст, обрезая его по границам окна."""
    if win is None:
        return
    try:
        height, width = win.getmaxyx()
        if y < 0 or y >= height or x < 0 or x >= width - 1:
            return
        value = str(text).replace("\t", "    ").replace("\x00", "")
        max_length = max(0, width - x - 1)
        if max_length == 0:
            return
        win.addstr(y, x, value[:max_length], attr)
    except (curses.error, UnicodeError, TypeError):
        # Ошибка curses при выводе в самый край окна не должна завершать игру.
        pass


def _safe_addch(win, y, x, char, attr=0):
    try:
        height, width = win.getmaxyx()
        if 0 <= y < height and 0 <= x < width - 1:
            win.addch(y, x, char, attr)
    except curses.error:
        pass


def _draw_panel(win, title=None):
    try:
        win.erase()
        win.box()
        if title:
            _safe_addstr(win, 0, 2, f" {title} ", curses.A_BOLD | curses.color_pair(1))
        win.refresh()
    except curses.error:
        pass


def _show_message(info_win, title, lines, wait=True):
    """Показывает сообщение с переносом строк."""
    _draw_panel(info_win, title)
    height, width = info_win.getmaxyx()
    y = 2
    for line in lines if isinstance(lines, (list, tuple)) else [lines]:
        for wrapped_line in wrap(str(line), max(10, width - 5)) or [""]:
            if y >= height - 2:
                break
            _safe_addstr(info_win, y, 2, wrapped_line)
            y += 1
        if y >= height - 2:
            break
    if wait and height > 2:
        _safe_addstr(info_win, height - 2, 2, "Нажмите любую клавишу...", curses.A_DIM)
    try:
        info_win.refresh()
        if wait:
            info_win.getch()
    except curses.error:
        pass


def _safe_callback(draw_callback, selected_item=None):
    """Вызывает callback как с аргументом, так и без него."""
    if not draw_callback:
        return
    try:
        parameters = inspect.signature(draw_callback).parameters
        if parameters:
            draw_callback(selected_item)
        else:
            draw_callback()
    except (TypeError, ValueError):
        try:
            draw_callback(selected_item)
        except TypeError:
            draw_callback()


def _safe_filename(value):
    """Оставляет в имени файла только безопасные символы."""
    value = re.sub(r"[\\/:*?\"<>|\x00-\x1f]", "_", str(value)).strip(" .")
    return value[:80] or "Безымянный персонаж"


def _format_value(value):
    if value is None:
        return "Не выбрано"
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, ensure_ascii=False, default=str)
    return str(value)


def create_menu(menu_win, title, options, draw_callback=None, selected=0, group=0):
    """Рисует меню с навигацией, страницами и безопасной обработкой размеров.

    Управление: стрелки — выбор, Enter — подтверждение, e/вправо — следующая
    страница, q/влево — предыдущая, Esc — назад (если пункт назад существует).
    """
    options = list(options or [])
    if not options:
        _show_message(menu_win, title, ["Здесь пока ничего нет."], wait=True)
        return None

    try:
        menu_win.keypad(True)
        menu_win.timeout(-1)
    except curses.error:
        pass

    height, width = menu_win.getmaxyx()
    page_size = max(1, min(25, height - 5))
    data = [options[i:i + page_size] for i in range(0, len(options), page_size)]
    group = max(0, min(int(group or 0), len(data) - 1))
    selected = max(0, min(int(selected or 0), len(data[group]) - 1))

    while True:
        try:
            height, width = menu_win.getmaxyx()
            page_size = max(1, min(25, height - 5))
            new_data = [options[i:i + page_size] for i in range(0, len(options), page_size)]
            if len(new_data) != len(data):
                current_item = data[group][selected] if data and data[group] else None
                data = new_data
                group = 0
                if current_item in data[0]:
                    selected = data[0].index(current_item)
                else:
                    selected = 0
            group = max(0, min(group, len(data) - 1))
            selected = max(0, min(selected, len(data[group]) - 1))

            menu_win.erase()
            menu_win.box()
            _safe_addstr(menu_win, 1, 2, title, curses.A_BOLD | curses.color_pair(1))
            if len(data) > 1:
                page_label = f"{group + 1}/{len(data)}"
                _safe_addstr(menu_win, 1, max(2, width - len(page_label) - 3), page_label, curses.A_DIM)

            visible = data[group]
            for i, option in enumerate(visible):
                attr = curses.A_BOLD | curses.color_pair(2) if i == selected else curses.A_NORMAL
                prefix = "› " if i == selected else "  "
                _safe_addstr(menu_win, 3 + i, 2, prefix + str(option), attr)

            if draw_callback:
                _safe_callback(draw_callback, visible[selected])

            footer = "↑↓ выбор  Enter выбрать"
            if len(data) > 1:
                footer += "  e/q страницы"
            _safe_addstr(menu_win, height - 2, 2, footer, curses.A_DIM)
            menu_win.refresh()
            key = menu_win.getch()
        except curses.error:
            return None

        if key == curses.KEY_RESIZE:
            continue
        if key == curses.KEY_UP:
            selected = (selected - 1) % len(data[group])
        elif key == curses.KEY_DOWN:
            selected = (selected + 1) % len(data[group])
        elif key in (curses.KEY_RIGHT, ord("e"), ord("E")) and len(data) > 1:
            group = (group + 1) % len(data)
            selected = 0
        elif key in (curses.KEY_LEFT, ord("q"), ord("Q")) and len(data) > 1:
            group = (group - 1) % len(data)
            selected = len(data[group]) - 1
        elif key in (curses.KEY_NPAGE,) and len(data) > 1:
            group = (group + 1) % len(data)
            selected = 0
        elif key in (curses.KEY_PPAGE,) and len(data) > 1:
            group = (group - 1) % len(data)
            selected = len(data[group]) - 1
        elif key in (10, 13, curses.KEY_ENTER):
            return data[group][selected]
        elif key in (27, curses.KEY_BACKSPACE, 127):
            for back_option in ("Назад", "Назад...", "Отмена", "В главное меню"):
                if back_option in options:
                    return back_option


def typewriter(win, text, y=0, x=0, delay=None):
    """Эффект печати с переносом строк и защитой от выхода за границы окна."""
    if delay is None:
        delay = ui_settings.get("Скорость текста", 0.008)
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    height, width = win.getmaxyx()
    current_y, current_x = y, x
    for char in str(text):
        if char == "\n" or current_x >= width - 2:
            current_y += 1
            current_x = x
            if char == "\n":
                continue
        if current_y >= height - 1:
            break
        _safe_addch(win, current_y, current_x, char)
        current_x += 1
        try:
            win.refresh()
        except curses.error:
            pass
        if delay and delay > 0:
            time.sleep(delay)


# ---------------------------------------------------------------------------
# СОЗДАНИЕ ПЕРСОНАЖА
# ---------------------------------------------------------------------------

def choose_name(menu_win):
    while True:
        try:
            curses.noecho()
            curses.curs_set(1)
        except curses.error:
            pass
        menu_win.erase()
        menu_win.box()
        _safe_addstr(menu_win, 1, 2, "Введите имя персонажа:", curses.A_BOLD)
        _safe_addstr(menu_win, 3, 2, "Имя: ")
        menu_win.refresh()
        try:
            curses.echo()
            raw_name = menu_win.getstr(3, 8, 40)
            name = raw_name.decode("utf-8", errors="replace").strip()
        except (curses.error, AttributeError):
            name = ""
        finally:
            try:
                curses.noecho()
                curses.curs_set(0)
            except curses.error:
                pass
        if name:
            return name
        _show_message(menu_win, "Некорректное имя", ["Имя не может быть пустым."], wait=True)


def choose_gender(menu_win):
    return create_menu(menu_win, "Выберите пол", ["Мужской", "Женский"])


def choose_race(menu_win):
    race_list = list(char_data.races.keys())
    return create_menu(menu_win, "Выберите расу", race_list)


def choose_job(menu_win, info_win):
    def draw_desc(item):
        info_win.erase()
        info_win.box()
        _safe_addstr(info_win, 1, 2, f"{item}", curses.A_BOLD | curses.color_pair(1))
        skills = char_data.life_paths.get(item, {}).get("skills", {})
        y = 3
        for key, value in skills.items():
            if y >= info_win.getmaxyx()[0] - 2:
                break
            _safe_addstr(info_win, y, 2, f"{key}: {value}")
            y += 1
        info_win.refresh()

    while True:
        life_paths = list(char_data.life_paths.keys())
        if not life_paths:
            _show_message(info_win, "Жизненный путь", ["Список жизненных путей пуст."])
            return None
        choice = create_menu(menu_win, "Выберите жизненный путь", life_paths, draw_desc)
        if choice is None:
            return None
        action = create_menu(menu_win, choice, ["Выбрать", "Отмена"])
        if action == "Выбрать":
            return choice
        if action is None:
            return None


def choose_scenario(menu_win):
    scenario_list = ["Первые шаги"]
    return create_menu(menu_win, "Выберите сценарий", scenario_list)


def choose_shuttle(menu_win, info_win):
    def draw_desc(item):
        info_win.erase()
        info_win.box()
        shuttle = shuttles.starting_shuttles.get(item, {})
        _safe_addstr(info_win, 1, 2, item, curses.A_BOLD | curses.color_pair(1))
        text = shuttle.get("desc", "Описание отсутствует.")
        y = 3
        for line in wrap(str(text), max(10, info_win.getmaxyx()[1] - 5)):
            _safe_addstr(info_win, y, 2, line)
            y += 1
        weapons = shuttle.get("weapons", [])
        weapon_count = Counter(weapons)
        result = []
        for weapon, count in weapon_count.items():
            name = shuttles.weapons_db.get(weapon, {}).get("name", str(weapon))
            result.append(f"{name} x{count}" if count > 1 else name)
        weapon_info = "Вооружение: " + (", ".join(result) if result else "нет данных")
        _safe_addstr(info_win, min(y + 1, info_win.getmaxyx()[0] - 2), 2, weapon_info)
        info_win.refresh()

    while True:
        choices = list(shuttles.starting_shuttles.keys())
        if not choices:
            _show_message(info_win, "Ангар", ["Нет доступных стартовых шаттлов."])
            return None
        choice = create_menu(menu_win, "Выберите шаттл", choices, draw_desc)
        if choice not in shuttles.starting_shuttles:
            return None
        action = create_menu(menu_win, choice, ["Выбрать", "Отмена"])
        if action == "Выбрать":
            return choice
        if action is None:
            return None


def character_creation(menu_win, info_win, stdscr):
    character = {
        "Имя": None,
        "Пол": None,
        "Возраст": None,
        "Раса": None,
        "Описание расы": None,
        "Государство": None,
        "Описание государства": None,
        "Жизненный путь": None,
        "Шаттл": None,
        "Сценарий": None,
        "Описание сценария": None,
    }

    traits = [
        "Имя",
        "Пол",
        "Возраст",
        "Раса",
        "Государство",
        "Жизненный путь",
        "Сценарий",
        "Стартовый шаттл",
        "Готово",
    ]

    base_value = 1
    skills = char_data.skills

    def skill_edit(skill, delta):
        current_value = skills[skill]
        if isinstance(current_value, dict):
            value = current_value.get("value", base_value)
            return max(1, min(5, value + delta))
        return max(1, min(5, current_value + delta))

    def show_skills(stdscr):
        skill_list = list(skills.keys())
        skill_list.insert(0, "Назад...")
        while True:
            skill_choice = create_menu(menu_win, "НАВЫКИ ПЕРСОНАЖА", skill_list)
            if skill_choice == "Назад..." or skill_choice is None:
                break
            if skill_choice in skills:
                info_win.erase()
                info_win.box()
                _safe_addstr(info_win, 1, 2, skill_choice, curses.A_BOLD | curses.A_UNDERLINE)
                skill_data = skills[skill_choice]
                short_desc = skill_data.get("short_desc", "") if isinstance(skill_data, dict) else ""
                long_desc = skill_data.get("long_desc", "") if isinstance(skill_data, dict) else ""
                _safe_addstr(info_win, 3, 2, short_desc)
                y = 5
                long_lines = long_desc if isinstance(long_desc, list) else str(long_desc).splitlines()
                for line in long_lines:
                    for part in wrap(str(line), max(10, info_win.getmaxyx()[1] - 5)) or [""]:
                        if y >= info_win.getmaxyx()[0] - 2:
                            break
                        _safe_addstr(info_win, y, 2, part)
                        y += 1
                info_win.refresh()

    def draw_info():
        info_win.erase()
        info_win.box()
        _safe_addstr(info_win, 1, 2, "ДОСЬЕ ПЕРСОНАЖА", curses.A_BOLD | curses.color_pair(1))
        row = 3
        for key, value in character.items():
            if key == "current_ship":
                continue
            if row >= info_win.getmaxyx()[0] - 2:
                break
            display_value = _format_value(value)
            _safe_addstr(info_win, row, 2, f"{key}: {display_value}")
            row += 1
        info_win.refresh()

    while True:
        local_traits = traits.copy()
        if "Навыки..." not in local_traits:
            local_traits.insert(-1, "Навыки...")
        action = create_menu(menu_win, "Создание персонажа", local_traits, draw_info)

        if action == "Имя":
            character["Имя"] = choose_name(menu_win)
        elif action == "Пол":
            character["Пол"] = choose_gender(menu_win)
        elif action == "Возраст":
            age_options = [str(age) for age in range(18, 81, 2)]
            character["Возраст"] = create_menu(menu_win, "Выберите возраст", age_options)
        elif action == "Раса":
            character["Раса"] = choose_race(menu_win)
            character["Описание расы"] = descriptions.get(character["Раса"], "Описание отсутствует.")
        elif action == "Государство":
            states = getattr(char_data, "governments", None)
            if isinstance(states, dict):
                state_names = list(states.keys())
            elif isinstance(states, (list, tuple)):
                state_names = list(states)
            else:
                state_names = ["Независимый путешественник"]
            character["Государство"] = create_menu(menu_win, "Выберите государство", state_names)
            if isinstance(states, dict) and character["Государство"] in states:
                character["Описание государства"] = states[character["Государство"]]
        elif action == "Жизненный путь":
            character["Жизненный путь"] = choose_job(menu_win, info_win)
        elif action == "Сценарий":
            character["Сценарий"] = choose_scenario(menu_win)
        elif action == "Стартовый шаттл":
            selected_shuttle = choose_shuttle(menu_win, info_win)
            if selected_shuttle:
                character["Шаттл"] = selected_shuttle
                character["current_ship"] = dict(shuttles.starting_shuttles[selected_shuttle])
        elif action == "Навыки...":
            show_skills(stdscr)
        elif action == "Готово":
            required_fields = ["Имя", "Пол", "Раса", "Жизненный путь", "Шаттл", "Сценарий"]
            missing_fields = [field for field in required_fields if not character.get(field)]
            if missing_fields:
                _show_message(info_win, "Не всё готово", ["Заполните обязательные поля:", ", ".join(missing_fields)])
                continue
            player.current_character = character
            update_character()
            character_saving(character)
            return character
        elif action is None:
            return None


def character_saving(character):
    os.makedirs(CHARACTERS_FOLDER, exist_ok=True)
    filename = os.path.join(CHARACTERS_FOLDER, _safe_filename(character.get("Имя", "Персонаж")) + ".json")
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(character, file, ensure_ascii=False, indent=4, default=str)
    return filename


def update_character():
    if not isinstance(getattr(player, "current_character", None), dict):
        return
    player.current_character.setdefault("debts", [])
    if player.current_character["debts"]:
        return
    current_ship = player.current_character.get("current_ship", {})
    ship_price = current_ship.get("price", 0) if isinstance(current_ship, dict) else 0
    try:
        loan = debt_system.create_loan(ingame_time.get_date(), ship_price)
        if loan is not None:
            player.current_character["debts"].append(loan)
    except (KeyError, TypeError, ValueError, AttributeError):
        # В отдельных стартовых кораблях кредит может отсутствовать.
        pass


def get_characters():
    folder = CHARACTERS_FOLDER
    os.makedirs(folder, exist_ok=True)
    character_names = []
    for filename in os.listdir(folder):
        if filename.endswith(".json"):
            character_name = filename[:-5]
            character_names.append(character_name)
    return sorted(character_names, key=str.casefold)


def select_character(name):
    filename = os.path.join(CHARACTERS_FOLDER, _safe_filename(name) + ".json")
    with open(filename, "r", encoding="utf-8") as file:
        player.current_character = json.load(file)
    if "current_ship" not in player.current_character and player.current_character.get("Шаттл"):
        player.current_character["current_ship"] = dict(
            shuttles.starting_shuttles.get(player.current_character["Шаттл"], {})
        )
    player.current_character.setdefault("debts", [])
    return player.current_character


# ---------------------------------------------------------------------------
# СОХРАНЕНИЯ И ЗАГРУЗКА
# ---------------------------------------------------------------------------

def save_game():
    """Сохраняет персонажа, систему и игровую дату в отдельный слот."""
    if not isinstance(getattr(player, "current_character", None), dict):
        return None
    os.makedirs(SAVES_FOLDER, exist_ok=True)
    character_name = player.current_character.get("Имя", "Сохранение")
    filename = os.path.join(SAVES_FOLDER, _safe_filename(character_name) + ".json")
    payload = {
        "version": 1,
        "saved_at": datetime.now().isoformat(timespec="seconds"),
        "character": player.current_character,
        "system": getattr(gen, "current", None),
        "game_time": ingame_time.current.isoformat(),
        "current_poi": getattr(player, "current_poi", None),
        "current_station": getattr(player, "current_station", None),
    }
    temporary_filename = filename + ".tmp"
    with open(temporary_filename, "w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=4, default=str)
    os.replace(temporary_filename, filename)
    return filename


def get_saves():
    os.makedirs(SAVES_FOLDER, exist_ok=True)
    return sorted(
        [filename[:-5] for filename in os.listdir(SAVES_FOLDER) if filename.endswith(".json")],
        key=str.casefold,
    )


def load_game(name):
    filename = os.path.join(SAVES_FOLDER, _safe_filename(name) + ".json")
    with open(filename, "r", encoding="utf-8") as file:
        payload = json.load(file)
    player.current_character = payload.get("character", {})
    player.current_character.setdefault("debts", [])
    if payload.get("system"):
        gen.current = payload["system"]
    if payload.get("game_time"):
        ingame_time.current = datetime.fromisoformat(payload["game_time"])
    if payload.get("current_poi") is not None:
        player.current_poi = payload["current_poi"]
    if payload.get("current_station") is not None:
        player.current_station = payload["current_station"]
    player.current_system = sys_gen.generate_system(gen.current)
    return player.current_character


def new_game(menu_win, info_win, map_win, stdscr, player_win):
    while True:
        choice = create_menu(menu_win, "Новая игра", ["Начать", "Создать персонажа", "Назад"])
        if choice in ("Назад", None):
            return
        if choice == "Создать персонажа":
            character = character_creation(menu_win, info_win, stdscr)
            if character:
                _show_message(info_win, "Персонаж создан", [f"{character['Имя']} готов к путешествию."])
            continue
        if choice == "Начать":
            characters = get_characters()
            if not characters:
                _show_message(info_win, "Нет персонажей", ["Сначала создайте персонажа."])
                continue
            selected_character = create_menu(menu_win, "Выберите персонажа", characters)
            if not selected_character:
                continue
            try:
                select_character(selected_character)
                ingame_time.current = datetime(3101, 1, 1)
                player.current_poi = None
                player.current_system = sys_gen.generate_system(gen.current)
                main_game(menu_win, info_win, map_win, stdscr, player_win)
            except (OSError, ValueError, json.JSONDecodeError) as error:
                _show_message(info_win, "Ошибка загрузки персонажа", [str(error)])


# ---------------------------------------------------------------------------
# КОСМИЧЕСКИЕ СТАНЦИИ
# ---------------------------------------------------------------------------

def bar(menu_win, info_win, map_win, stdscr, player_win):
    visitors, acts = d_g.general("Бар")
    info_win.erase()
    info_win.box()
    _safe_addstr(info_win, 1, 2, "Текущие посетители:", curses.A_BOLD | curses.color_pair(1))
    for i, item in enumerate(visitors):
        if i >= info_win.getmaxyx()[0] - 4:
            break
        _safe_addstr(info_win, i + 3, 3, item)
    info_win.refresh()
    bar_acts = create_menu(menu_win, "Бар", acts)
    if bar_acts in ("Назад", None):
        return space_station
    return bar


def docks(menu_win, info_win, map_win, stdscr, player_win):
    dock_menu = ["Взлететь...", "Осмотр кораблей", "Ремонт и модификации", "Назад"]
    selected = create_menu(menu_win, "Верфь", dock_menu)
    if selected == "Взлететь...":
        _show_message(info_win, "Подготовка к взлёту", ["Швартовочные крепления отсоединены.", "Шаттл готов к вылету."], wait=False)
        if random.random() < 0.50:
            event.event(stdscr, event.distress_call_event)
        return travel_menu
    if selected == "Осмотр кораблей":
        _show_message(info_win, "Верфь", ["На доступных площадках обслуживаются гражданские и грузовые суда."])
    elif selected == "Ремонт и модификации":
        _show_message(info_win, "Технический отдел", ["Система ремонта пока находится в разработке."])
    return space_station


def black_market(menu_win, info_win, map_win, stdscr, player_win):
    blackmarket_volumes = {
        "Отсутствует": 0,
        "В тени": 1,
        "Ведет дела": 2,
        "Открытая торговля": 4,
        "Черная станция": 5,
    }
    activity_data = player.current_station.get("black_market_activity", ["Отсутствует"])
    activity = activity_data[0] if activity_data else "Отсутствует"
    offer_amount = blackmarket_volumes.get(activity, 0)
    offers = {}
    for i in range(offer_amount):
        offer = black_m_gen.create_offer()
        offers[str(offer["id"])] = offer

    if not offers:
        _show_message(info_win, "Черный рынок", [f"Активность рынка: {activity}.", "Сейчас предложений нет."])
        return space_station

    def get_offer(item=None):
        if item is None:
            return
        offer = offers.get(str(item), {})
        info_win.erase()
        info_win.box()
        _safe_addstr(info_win, 1, 2, f"Предложение №{item}", curses.A_BOLD | curses.color_pair(1))
        y = 3
        for key, value in offer.items():
            if y >= info_win.getmaxyx()[0] - 2:
                break
            _safe_addstr(info_win, y, 2, f"{key}: {_format_value(value)}")
            y += 1
        info_win.refresh()

    selected_offer = create_menu(menu_win, "Черный рынок — предложения", list(offers.keys()), get_offer)
    if selected_offer:
        _show_message(info_win, "Черный рынок", ["Просмотр предложения:", _format_value(offers.get(str(selected_offer), {}))])
    return space_station


def save_poi(current_poi, data):
    folder = poi_folder
    os.makedirs(folder, exist_ok=True)
    filename = os.path.join(folder, _safe_filename(current_poi) + ".json")
    temporary_filename = filename + ".tmp"
    with open(temporary_filename, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4, default=str)
    os.replace(temporary_filename, filename)
    return filename


def space_station(menu_win, info_win, map_win, stdscr, player_win):
    _draw_panel(info_win, player.current_poi)
    name = os.path.join(poi_folder, _safe_filename(player.current_poi) + ".json")
    os.makedirs(poi_folder, exist_ok=True)
    if os.path.exists(name):
        try:
            with open(name, "r", encoding="utf-8") as file:
                station = json.load(file)
        except (OSError, json.JSONDecodeError):
            station = station_gen.station_gen(player.current_system, player.current_poi)
    else:
        station = station_gen.station_gen(player.current_system, player.current_poi)
    player.current_station = station
    save_poi(player.current_poi, station)

    departments = list(station.get("departments", ["Бар", "Верфь", "Торговый терминал"]))
    if "Назад" not in departments:
        departments.append("Назад")
    department = create_menu(menu_win, "Космическая станция", departments)
    try:
        if department == "Бар":
            return bar
        if department == "Торговый терминал":
            economy.init(stdscr, station.get("economy", {}), station.get("economy_life", {}))
        elif department == "Верфь":
            return docks
        elif department == "Технические тоннели":
            return black_market
        elif department == "Назад" or department is None:
            return travel_menu
    finally:
        save_poi(player.current_poi, station)
    return space_station


# ---------------------------------------------------------------------------
# КАРТА И ПЕРЕМЕЩЕНИЕ
# ---------------------------------------------------------------------------

def galaxy_map(menu_win, info_win, map_win, stdscr, player_win):
    global ingame_time
    connections_data = getattr(gen, "connections", {})
    # В генераторах галактики связи обычно представлены списком соседних систем,
    # но поддерживаем и словарь, чтобы не привязываться к одной реализации.
    if isinstance(connections_data, dict) and gen.current in connections_data:
        connections = connections_data[gen.current]
    else:
        connections = connections_data
    if isinstance(connections, dict):
        connections = list(connections.keys())
    else:
        connections = list(connections or [])
    if gen.current in connections:
        connections.remove(gen.current)
    connections.append("Назад")
    another_system = create_menu(menu_win, "Выберите систему назначения", connections)
    if another_system in ("Назад", None):
        return travel_menu

    distance = gen.get_distance(gen.current, another_system)
    _show_message(info_win, "Планирование маршрута", [
        f"Пункт назначения: {another_system}",
        f"Расчётное время полёта: {distance} дн.",
    ], wait=False)
    confirm = create_menu(menu_win, "Подтверждение полета", ["Отправиться в путь...", "Отмена"])
    if confirm == "Отправиться в путь...":
        ingame_time.add_time(distance, "day")
        gen.current = another_system
        player.current_system = sys_gen.generate_system(gen.current)
        _show_message(info_win, "Прыжок завершён", [f"Вы прибыли в систему {gen.current}."] , wait=False)
        map_generator(map_win)
    return travel_menu


def travel_menu(menu_win, info_win, map_win, stdscr, player_win):
    player.current_system = sys_gen.generate_system(gen.current)
    poi_list = list(sys_gen.system_info.get("ОБЪЕКТЫ", []))
    poi_list.extend(["Назад", "В другую систему..."])
    travel = create_menu(menu_win, "Перемещение", poi_list)

    if travel == "Назад" or travel is None:
        return gameplay
    if travel == "В другую систему...":
        return galaxy_map
    if "Космическая станция" in str(travel):
        player.current_poi = travel
        return space_station
    _show_message(info_win, "Объект обнаружен", [f"Объект {travel} пока нельзя посетить."])
    return travel_menu


# ---------------------------------------------------------------------------
# КОРАБЛЬ И СВЯЗЬ
# ---------------------------------------------------------------------------

def ship_menu(menu_win, info_win, map_win, stdscr, player_win):
    menu = ["Вернуться за штурвал...", "Склад", "Каюты", "Осмотреться"]
    while True:
        current_ship = player.current_character.get("current_ship", {})
        choice = create_menu(menu_win, player.current_character.get("Шаттл", "Шаттл"), menu)
        if choice == "Вернуться за штурвал..." or choice is None:
            return gameplay
        if choice == "Осмотреться":
            text = [
                "Коридоры шаттла освещаются тусклыми лампами.",
                "Вокруг тишина, кроме отдаленного гула генератора.",
            ]
            info_win.erase()
            info_win.box()
            for i, line in enumerate(text):
                typewriter(info_win, line, i + 1, 2)
            info_win.refresh()
            info_win.getch()
        elif choice == "Каюты":
            _show_message(info_win, "Жилой отсек", [
                "Небольшие каюты рассчитаны на экипаж и пассажиров.",
                f"Каюты: {current_ship.get('cabins', 'нет данных')}",
            ])
        elif choice == "Склад":
            storage = current_ship.get("storage", {})
            if not storage:
                _show_message(info_win, "Склад", ["На складе пусто."])
            else:
                _show_message(info_win, "Склад корабля", [f"{key}: {value}" for key, value in storage.items()])


def receiver(menu_win, info_win, map_win, stdscr, player_win):
    selected_freq = 0
    step = 0.1
    step = round(step, 3)
    current_freq = 0.0
    current_freq_range = None
    freq_range_dict = c.freq_range_dict
    signals = c.signals

    def signal_corrupt(signal, quality):
        result = ""
        for ch in str(signal):
            if ch == " ":
                result += " "
            elif random.random() < quality:
                result += ch
            else:
                result += random.choice(string.ascii_letters)
        return result

    def signal_info():
        y = 7
        for signal in signals:
            distance = abs(current_freq - signal["freq"])
            sigma = 0.12
            quality = math.exp(-(distance ** 2) / (2 * sigma ** 2))
            if quality > 0.05 and y < info_win.getmaxyx()[0] - 2:
                text = signal_corrupt(signal["text"], quality)
                _safe_addstr(info_win, y, 2, f"{signal['freq']}: {text}")
                y += 1

    def comms_info():
        info_win.erase()
        info_win.box()
        _safe_addstr(info_win, 1, 2, "ПРИЁМНИК СИГНАЛОВ", curses.A_BOLD | curses.color_pair(1))
        _safe_addstr(info_win, 3, 2, f"Шаг настройки: {step:.3f} МГц")
        _safe_addstr(info_win, 4, 2, f"Диапазон: {current_freq_range if current_freq_range is not None else 'не выбран'}")
        _safe_addstr(info_win, 5, 2, f"Частота: {current_freq:.3f} МГц")
        signal_info()
        info_win.refresh()

    menu = ["Выключить приемник...", "Выбрать диапазон", "Настроить частоту"]
    while True:
        choice = create_menu(menu_win, "Приемник сигналов", menu, comms_info)
        if choice == "Выключить приемник..." or choice is None:
            return comms
        if choice == "Выбрать диапазон":
            current_freq_range = create_menu(menu_win, "Диапазоны связи", list(freq_range_dict.keys()), comms_info)
            if current_freq_range is not None:
                current_freq = (
                    freq_range_dict[current_freq_range]["min_freq"] +
                    freq_range_dict[current_freq_range]["max_freq"]
                ) / 2
        elif choice == "Настроить частоту":
            while True:
                freq_menu = ["Вернуться к приемнику...", "Изменить шаг", "Увеличить", "Уменьшить"]
                freq_choice = create_menu(menu_win, "Настройка частоты", freq_menu, comms_info, selected=selected_freq)
                if freq_choice == "Изменить шаг":
                    selected_freq = 1
                    step = 0.01 if step == 0.1 else 0.1
                elif freq_choice == "Увеличить":
                    selected_freq = 2
                    current_freq += step
                elif freq_choice == "Уменьшить":
                    selected_freq = 3
                    current_freq -= step
                elif freq_choice == "Вернуться к приемнику..." or freq_choice is None:
                    break
                if current_freq_range in freq_range_dict:
                    current_freq = max(
                        freq_range_dict[current_freq_range]["min_freq"],
                        min(freq_range_dict[current_freq_range]["max_freq"], current_freq),
                    )


def scanner(menu_win, info_win, map_win, stdscr, player_win):
    scan_data = player.current_system.get("active_shuttles", {})
    if not isinstance(scan_data, dict):
        scan_data = {}
    _show_message(info_win, "Сканер", [f"Обнаружено сигнатур: {len(scan_data)}"], wait=False)
    menu = [str(key) for key in scan_data.keys()]
    menu.insert(0, "Назад...")

    def get_ship(choice):
        if choice in scan_data:
            return scan_data[choice]
        try:
            return scan_data.get(int(choice))
        except (TypeError, ValueError):
            return None

    while True:
        choice = create_menu(menu_win, "Сканирование", menu)
        if choice == "Назад..." or choice is None:
            return comms
        ship = get_ship(choice)
        if not isinstance(ship, dict):
            _show_message(info_win, "Сканер", ["Данные сигнатуры повреждены или недоступны."])
            continue

        while True:
            another_choice = create_menu(menu_win, str(ship.get("type", "Неизвестный объект")), [
                "Назад", "Связаться...", "Прочитать данные маяка"
            ])
            if another_choice == "Назад" or another_choice is None:
                break
            if another_choice == "Прочитать данные маяка":
                _show_message(info_win, "Данные маяка", [
                    f"Тип судна: {ship.get('type', 'неизвестно')}",
                    f"Регистрационный номер: {ship.get('registration', 'нет данных')}",
                    f"Капитан: {ship.get('captain', {}).get('name', 'нет данных')}",
                ])
            elif another_choice == "Связаться...":
                captain = ship.get("captain", {})
                captain_name = captain.get("name", "Неизвестный капитан")
                info_win.erase()
                info_win.box()
                typewriter(info_win, f"— Приём, это капитан судна {captain_name}. Чего вы хотите?", 1, 2)
                info_win.refresh()
                dialogue = ["Назад...", "Куда вы летите?", "Откуда ведете путь?", "Что везете?"]
                while True:
                    yet_another_choice = create_menu(menu_win, captain_name, dialogue)
                    if yet_another_choice == "Назад..." or yet_another_choice is None:
                        break
                    if yet_another_choice == "Куда вы летите?":
                        answer = f"— Мы летим в {ship.get('destination', 'неизвестное место')}"
                    elif yet_another_choice == "Откуда ведете путь?":
                        answer = f"— Вылетели из {ship.get('start', 'неизвестной системы')}"
                    else:
                        cargo = ship.get("transport", {}).get("cargo", "ничего особенного")
                        answer = f"— У нас на борту только {cargo}"
                    info_win.erase()
                    info_win.box()
                    typewriter(info_win, answer, 1, 2)
                    info_win.refresh()


def comms(menu_win, info_win, map_win, stdscr, player_win):
    menu = ["Вернуться за штурвал...", "Запустить приемник", "Активировать сканер"]
    choice = create_menu(menu_win, "Связь", menu)
    if choice == "Вернуться за штурвал..." or choice is None:
        return gameplay
    if choice == "Запустить приемник":
        return receiver
    if choice == "Активировать сканер":
        return scanner
    return comms


# ---------------------------------------------------------------------------
# ИГРОВОЙ ПРОЦЕСС
# ---------------------------------------------------------------------------

def _show_system_info(info_win):
    current_system = getattr(player, "current_system", {}) or {}
    lines = [f"Текущая система: {gen.current}"]
    for key, value in current_system.items():
        if key == "active_shuttles":
            lines.append(f"Активных сигнатур: {len(value)}")
        elif isinstance(value, (str, int, float)):
            lines.append(f"{key}: {value}")
    _show_message(info_win, "Сведения о системе", lines)


def _show_character_info(info_win):
    character = getattr(player, "current_character", {}) or {}
    lines = [f"{key}: {_format_value(value)}" for key, value in character.items() if key != "current_ship"]
    current_ship = character.get("current_ship", {})
    if isinstance(current_ship, dict):
        lines.append(f"Корабль: {current_ship.get('name', character.get('Шаттл', 'неизвестно'))}")
        if "price" in current_ship:
            lines.append(f"Стоимость корабля: {current_ship['price']}")
    _show_message(info_win, "Персонаж", lines or ["Нет данных персонажа."])


def gameplay(menu_win, info_win, map_win, stdscr, player_win):
    info_win.erase()
    info_win.box()
    _safe_addstr(info_win, 1, 2, f"Вы находитесь в системе {gen.current}", curses.A_BOLD | curses.color_pair(1))
    _safe_addstr(info_win, 3, 2, "Корабль готов к выполнению приказов.")
    info_win.refresh()

    choice = create_menu(menu_win, "VOYAGER — БОРТОВАЯ СИСТЕМА", gameplay_menu)
    if choice == "Перемещение":
        return travel_menu
    if choice == "Система":
        _show_system_info(info_win)
        return gameplay
    if choice == "Корабль":
        return ship_menu
    if choice == "Персонаж":
        _show_character_info(info_win)
        return gameplay
    if choice == "Связь":
        return comms
    if choice == "Сохранить игру":
        try:
            filename = save_game()
            _show_message(info_win, "Сохранение", [f"Игра сохранена: {os.path.basename(filename)}"] if filename else ["Нет активного персонажа для сохранения."])
        except (OSError, TypeError, ValueError) as error:
            _show_message(info_win, "Ошибка сохранения", [str(error)])
        return gameplay
    if choice == "В главное меню" or choice is None:
        return None
    return gameplay


def player_info(player_win):
    player_win.erase()
    player_win.box()
    character = getattr(player, "current_character", {}) or {}
    current_system = getattr(player, "current_system", {}) or {}
    _safe_addstr(player_win, 1, 2, "ЭКИПАЖ", curses.A_BOLD | curses.color_pair(1))
    _safe_addstr(player_win, 3, 2, f"Имя: {character.get('Имя', '—')}")
    _safe_addstr(player_win, 4, 2, f"Шаттл: {character.get('Шаттл', '—')}")
    _safe_addstr(player_win, 5, 2, f"Дата: {ingame_time.get_date()}")
    _safe_addstr(player_win, 7, 2, f"Система: {gen.current}")
    _safe_addstr(player_win, 8, 2, f"Звезда: {current_system.get('ЗВЕЗДА', '—')}")
    ship = character.get("current_ship", {})
    if isinstance(ship, dict):
        if "fuel" in ship:
            _safe_addstr(player_win, 10, 2, f"Топливо: {ship['fuel']}")
        if "hull" in ship:
            _safe_addstr(player_win, 11, 2, f"Корпус: {ship['hull']}")
    player_win.refresh()


def map_generator(map_win):
    try:
        map_win.erase()
        map_win.box()
        gen.draw_map(map_win)
        map_win.refresh()
    except (curses.error, AttributeError, KeyError, TypeError):
        _draw_panel(map_win, "Карта")
        _safe_addstr(map_win, 2, 2, "Карта недоступна.")
        map_win.refresh()


class GameTime:
    def __init__(self):
        # Начальная дата игрового мира
        self.current = datetime(3101, 1, 1)

    def add_time(self, amount, unit):
        if unit == "year":
            self.current += relativedelta(years=amount)
        elif unit == "month":
            self.current += relativedelta(months=amount)
        elif unit == "week":
            self.current += relativedelta(weeks=amount)
        elif unit == "day":
            self.current += relativedelta(days=amount)
        elif unit == "hour":
            self.current += relativedelta(hours=amount)
        elif unit == "minute":
            self.current += relativedelta(minutes=amount)
        else:
            raise ValueError(f"Неизвестная единица времени: {unit}")

        character = getattr(player, "current_character", None)
        if isinstance(character, dict):
            for loan in character.get("debts", []):
                try:
                    debt_system.loan_payment(loan, self.get_date())
                except (KeyError, TypeError, ValueError, AttributeError):
                    continue

    def get_date(self):
        # Возвращает текущую игровую дату
        return self.current.strftime("%d.%m.%Y")

    def get_datetime(self):
        # Возвращает дату и время
        return self.current.strftime("%d.%m.%Y %H:%M")


ingame_time = GameTime()


def main_game(menu_win, info_win, map_win, stdscr, player_win):
    state = gameplay
    if not getattr(player, "current_system", None):
        player.current_system = sys_gen.generate_system(gen.current)
    while callable(state):
        map_generator(map_win)
        player_info(player_win)
        next_state = state(menu_win, info_win, map_win, stdscr, player_win)
        # None — явный выход из игрового процесса в главное меню.
        if next_state is None:
            break
        if not callable(next_state):
            state = gameplay
        else:
            state = next_state


# ---------------------------------------------------------------------------
# НАСТРОЙКИ И ГЛАВНОЕ МЕНЮ
# ---------------------------------------------------------------------------

def settings_menu(menu_win, info_win):
    while True:
        color_label = "Цветной интерфейс: Вкл" if ui_settings["Цветной интерфейс"] else "Цветной интерфейс: Выкл"
        tips_label = "Подсказки: Вкл" if ui_settings["Подсказки"] else "Подсказки: Выкл"
        speed_label = f"Скорость текста: {ui_settings['Скорость текста']:.3f} сек."
        choice = create_menu(menu_win, "Настройки", [color_label, tips_label, speed_label, "Сбросить настройки", "Назад"])
        if choice == "Назад" or choice is None:
            _init_colors()
            return
        if choice.startswith("Цветной интерфейс"):
            ui_settings["Цветной интерфейс"] = not ui_settings["Цветной интерфейс"]
            _init_colors()
        elif choice.startswith("Подсказки"):
            ui_settings["Подсказки"] = not ui_settings["Подсказки"]
        elif choice.startswith("Скорость текста"):
            speeds = ["0.000", "0.003", "0.008", "0.015", "0.030"]
            selected_speed = create_menu(menu_win, "Скорость печати", speeds)
            if selected_speed is not None:
                ui_settings["Скорость текста"] = float(selected_speed)
        elif choice == "Сбросить настройки":
            ui_settings.update({"Цветной интерфейс": True, "Скорость текста": 0.008, "Подсказки": True})
            _init_colors()


def load_menu(menu_win, info_win, map_win, stdscr, player_win):
    saves = get_saves()
    if not saves:
        _show_message(info_win, "Загрузка", ["Сохранений пока нет.", "Начните новую игру и используйте пункт «Сохранить игру»."])
        return
    selected_save = create_menu(menu_win, "Выберите сохранение", saves + ["Назад"])
    if selected_save in (None, "Назад"):
        return
    try:
        load_game(selected_save)
        main_game(menu_win, info_win, map_win, stdscr, player_win)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        _show_message(info_win, "Не удалось загрузить сохранение", [str(error)])


def main(stdscr):
    try:
        curses.curs_set(0)
        curses.noecho()
        stdscr.keypad(True)
    except curses.error:
        pass
    _init_colors()

    while True:
        height, width = stdscr.getmaxyx()
        if height < 16 or width < 60:
            stdscr.erase()
            _safe_addstr(stdscr, 1, 2, "Для игры требуется окно терминала не меньше 60x16.", curses.A_BOLD)
            _safe_addstr(stdscr, 3, 2, f"Текущий размер: {width}x{height}")
            _safe_addstr(stdscr, 5, 2, "Увеличьте окно и нажмите любую клавишу.")
            stdscr.refresh()
            stdscr.getch()
            continue

        menu_width = max(27, min(36, width // 3))
        content_width = width - menu_width
        top_height = max(7, height // 2)
        bottom_height = height - top_height
        map_width = max(20, (content_width * 2) // 3)
        player_width = content_width - map_width

        # Все окна укладываются в границы терминала и не перекрывают друг друга.
        menu_win = curses.newwin(height, menu_width, 0, 0)
        info_win = curses.newwin(top_height, content_width, 0, menu_width)
        map_win = curses.newwin(bottom_height, map_width, top_height, menu_width)
        player_win = curses.newwin(bottom_height, player_width, top_height, menu_width + map_width)
        for window in (menu_win, info_win, map_win, player_win):
            try:
                window.keypad(True)
            except curses.error:
                pass

        _draw_panel(info_win, "ЦЕНТР УПРАВЛЕНИЯ VOYAGER")
        _safe_addstr(info_win, 2, 2, "Космическая экспедиция начинается здесь.")
        _safe_addstr(info_win, 4, 2, "Выберите действие в меню слева.")
        info_win.refresh()
        _draw_panel(map_win, "НАВИГАЦИОННЫЙ ЭКРАН")
        _safe_addstr(map_win, 2, 2, "Карта появится после начала игры.")
        map_win.refresh()
        _draw_panel(player_win, "ПИЛОТ")
        _safe_addstr(player_win, 2, 2, "Нет активного персонажа.")
        player_win.refresh()

        action = create_menu(menu_win, "ГЛАВНОЕ МЕНЮ", main_menu)
        if action == "Выход" or action is None:
            break
        if action == "Новая игра":
            new_game(menu_win, info_win, map_win, stdscr, player_win)
        elif action == "Загрузка":
            load_menu(menu_win, info_win, map_win, stdscr, player_win)
        elif action == "Настройки":
            settings_menu(menu_win, info_win)
        elif action == "Об игре":
            _show_message(info_win, "VOYAGER", [
                "Текстовая космическая RPG.",
                "Исследуйте системы, посещайте станции, принимайте сигналы и следите за финансами.",
                "Управление: стрелки, Enter, e/q для страниц меню.",
            ])


if __name__ == "__main__":
    curses.wrapper(main)
