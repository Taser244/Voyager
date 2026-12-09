# модули питона
import curses
import json
import os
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


# КОМЕНТЫ В ТРОЕТОЧИЯХ ОТ ЛУКАВОГО, НЕ СЛУШАЙ ИХ

poi_folder = "poi"


main_menu = [
	"Новая игра",
	"Загрузка*",
	"Настройки*",
	"Скачать стиллер",
	"Выход"
]


gameplay_menu = [
	"Перемещение",
	"Система*",
	"Корабль",
	"Персонаж*",
	"Связь",
]


descriptions = {
	"Человек": "Самая распространенная раса в галактике.",
	"Дворф": "Низкорослые мастера с большой любовью к алкоголю.",
	"Слаймолюд": "Человекоподобное желе с удивительными навыками мимикрии",
	"Дизор": "Сильные и гордые прямоходящие ящеры из дальних секторов",
	"Афинт": "Птицеподобные странники из глубин космоса.",
	"Нахлант": "Высокие антропоморфные пчелы с огромной самоотдачей.",
	"Квалл": "Невысокие и стройные амфибии с куполообразными головами"
}
desc_selected = 0

# Меню

# ПОЧИНИТЬ БАГ С ОШИБКОЙ - ПРИ СМЕНЕ СТРАНИЦЫ НУЖНО ПЕРЕНЕСТИ ВЫБРАННЫЙ ПУНКТ НА ПОСЛЕДНИЙ ИЛИ ПЕРВЫЙ НА СЛЕД СТРАНИЦЕ ЧТОБ НЕ СЛОМАТЬ ИНДЕКС

def create_menu(menu_win, title, options, draw_callback=None, selected=0, group=0):
	menu_win.timeout(500)
	#дробит список чтобы можно было выводить огромные списки блоками данных по 25
	data = [options[i:i+25] for i in range(0, len(options), 25)]
	while True:
		group = max(0, min(group, len(data) - 1))
		menu_win.clear()
		menu_win.box()

		menu_win.addstr(1, 2, title)
		# если список имеет много блоков, то добавляет возможность листать списки
		if len(data) > 1:
			line = str(str(group + 1) + "/" + str(len(data)))
			menu_win.addstr(1, len(title) + 3, line)

		for i, option in enumerate(data[group]):
			if i == selected:
				menu_win.addstr(3 + i, 2, option, curses.A_REVERSE)
			else:
				menu_win.addstr(3 + i, 2, option)

		if draw_callback:
			if draw_callback.__name__ == "draw_desc":
				draw_callback(data[group][selected])
			else:
				draw_callback()

		menu_win.refresh()

		key = menu_win.getch()

		if key == curses.KEY_UP:
			selected = (selected - 1) % len(data[group])
			desc_selected = data[group][selected]

		elif key == curses.KEY_DOWN:
			selected = (selected + 1) % len(data[group])
			desc_selected = data[group][selected]

		elif key in (10, 13, curses.KEY_ENTER):
			return data[group][selected]
		elif key == ord("e"):
			selected = 0
			group += 1
		elif key == ord("q"):
			selected = 0
			group -= 1


def typewriter(win, text, y=0, x=0, delay=0.01):
    curses.curs_set(0)  # Скрыть курсор

    for i, char in enumerate(text):
        win.addch(y, x + i, char)
        win.refresh()
        time.sleep(delay)
    curses.flushinp()

# Выбор характеристик
def choose_name(menu_win):
	while True:
		curses.echo()
		menu_win.clear()
		menu_win.box()
		menu_win.addstr(1, 2, "Введите ваше имя: ")

		name = menu_win.getstr()
		key = menu_win.getch()

		if key in (10, 13, curses.KEY_ENTER):
			name = name.decode("utf-8")
			return name

def choose_gender(menu_win):
	return create_menu(menu_win,"Выберите пол",["Мужской", "Женский"])

def choose_race(menu_win):
	race_list = list(char_data.races.keys())
	return create_menu(menu_win,"Выберите расу", race_list)

def choose_job(menu_win, info_win):

	def draw_desc(item):
		info_win.clear()
		info_win.box()
		skills = char_data.life_paths[item]["skills"]
		aboba = []
		for key, value in skills.items():
			text = f"{key}: {value}"
			aboba.append(text)

		for i in range(len(aboba)):
			info_win.addstr(i + 1, 2, aboba[i])
			
		info_win.refresh()
	
	menu_win.nodelay(True)

	while True:
		life_paths = list(char_data.life_paths.keys())
		choice = create_menu(menu_win,"Выберите Жизненный путь", life_paths, draw_desc)
		action = create_menu(menu_win, choice, ["Выбрать", "Отмена"])
		if action == "Выбрать":
			return choice


def choose_scenario(menu_win):
	scenario_list = ["Первые шаги"]
	return create_menu(menu_win,"Выберите сценарий", scenario_list)

races = char_data.races

def choose_shuttle(menu_win, info_win):
	
	def draw_desc(item):
		info_win.clear()
		info_win.box()

		text = shuttles.starting_shuttles[item]["desc"]
		weapons = shuttles.starting_shuttles[item]["weapons"]
		weapon_count = Counter(weapons)
		result = []
		for weapon, count in weapon_count.items():
			name = shuttles.weapons_db[weapon]["name"]
	
			if count > 1:
				result.append(f"{name} x{count}")
			else:
				result.append(name)

		weapon_info = "Вооружение: " + str(result)

		info_win.addstr(1, 2, text)
		info_win.addstr(3, 2, weapon_info)
			
		info_win.refresh()

	while True:
		info_win.clear()
		info_win.box()
		info_win.refresh()

		choice = create_menu(menu_win, "Выберете шаттл", list(shuttles.starting_shuttles.keys()), draw_desc)
		if choice not in shuttles.starting_shuttles:
			continue

		info_win.clear()
		info_win.box()
		
		info_win.refresh()
		action = create_menu(menu_win, choice, ["Выбрать", "Отмена"])
		if action == "Выбрать":
			return choice


	

# Создание персонажа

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
		"Описание сценария": None
	}

	traits = [
		"Имя",
		"Пол",
		"Раса",
		"Государство",
		"Жизненный путь",
		"Сценарий",
		"Стартовый шаттл",
		"Готово"
	]

	base_value = 1
	
	# БЕРЕТ ИЗ ФАЙЛА CHARACTER_DATA
	skills = char_data.skills

	def skill_edit(skill, delta):
		return max(1, min(5, skills[skill] + delta))

	def show_skills(stdscr):
		height, width = stdscr.getmaxyx()

		# Отступы от краёв
		root_h = height - 2
		root_w = width - 87
		root_y = 1
		root_x = 1

		skill_win = curses.newwin(root_h, root_w, root_y, root_x)
		skill_win.keypad(True)
		skill_win.box()
		
		skill_list = list(skills.keys())
		skill_list.insert(0, "Назад...")
		while True:
			skill_choice = create_menu(skill_win, "НАВЫКИ", skill_list)
			if skill_choice in skills:
				info_win.clear()
				info_win.box()

				text = skills[skill_choice]["long_desc"]

				info_win.addstr(1, 2, skill_choice, curses.A_UNDERLINE)
				info_win.addstr(2, 2, skills[skill_choice]["short_desc"])
				for i in range(len(text)):
					info_win.addstr(i + 4, 2, text[i])
				info_win.refresh()
			if skill_choice == "Назад...":
				break


	def draw_info():
		info_win.clear()
		info_win.box()

		info_win.addstr(1, 2, "Текущий персонаж")

		row = 3

		for key, value in character.items():
			if value is None:
				value = "Не выбрано"
			if key == "current_ship":
				continue

			info_win.addstr(row, 2, f"{key}: {value}")
			row += 1
		
		info_win.refresh()


	while True:
		local_traits = traits
		if "Навыки..." not in local_traits:
			local_traits.insert(-1, "Навыки...")

		action = create_menu(menu_win, "Создание персонажа", local_traits, draw_info)

		if action == "Пол":
			character["Пол"] = choose_gender(menu_win)

		elif action == "Раса":
			character["Раса"] = choose_race(menu_win)
			character["Описание расы"] = descriptions[character["Раса"]]

		elif action == "Жизненный путь":
			character["Жизненный путь"] = choose_job(menu_win, info_win)

		elif action == "Сценарий":
			character["Сценарий"] = choose_scenario(menu_win)
		
		elif action == "Стартовый шаттл":
			character["Шаттл"] = choose_shuttle(menu_win, info_win)
			character["current_ship"] = shuttles.starting_shuttles[character["Шаттл"]]

		elif action == "Имя":
			character["Имя"] = choose_name(menu_win)

		elif action == "Навыки...":
			show_skills(stdscr)

		elif action == "Готово":
			player.current_character = character
			update_character()
			character_saving(character)
			return character

def character_saving(character):
	folder = "characters"
	filename = os.path.join(folder, str(character["Имя"]) + ".json")
	with open(filename, "w", encoding="utf-8") as file:
		json.dump(character, file, ensure_ascii=False, indent=4)

def update_character():
	player.current_character["debts"] = []
	player.current_character["debts"].append(debt_system.create_loan(ingame_time.get_date(), player.current_character["current_ship"]["price"]))


def get_characters():
	folder = "characters"
	character_names = []
	# проверка на папку персонажей
	if not os.path.exists(folder):
		print("Ты нахуй папку удалил")
		os.mkdir(folder)
	# поиск персонажей
	for filename in os.listdir(folder):
		if filename.endswith(".json"):
			character_name = filename[:-5]
			character_names.append(character_name)
	return character_names

def select_character(name):
	with open("characters/" + name + ".json", "r", encoding="utf-8") as file:
		player.current_character = json.load(file)

# Новая игра

def new_game(menu_win, info_win, map_win, stdscr, player_win):
	characters = get_characters()
	while True:

		choice = create_menu(menu_win, "Новая игра",["Начать", "Создать персонажа","Назад"])

		if choice == "Назад":
			return

		elif choice == "Создать персонажа":

			character = character_creation(menu_win,info_win, stdscr)

			info_win.clear()
			info_win.box()
			info_win.addstr(1, 2, "Персонаж создан!")

			row = 3

			info_win.addstr(1, 2, "Нажмите любую клавишу...")
			info_win.refresh()
			info_win.getch()

			return

		elif choice == "Начать":
			if not characters:
				info_win.addstr(1, 2, "У вас нет доступных персонажей! Создайте нового прежде чем играть")
				info_win.refresh()
			else:
				selected_character = create_menu(menu_win, "Выберете персонажа", characters)
				select_character(selected_character)
				main_game(menu_win, info_win, map_win, stdscr, player_win)


#"Перемещение",
# Система
#	"Корабль",
#	"Персонаж",
#	"Связь"

# КОСМИЧЕСКИЕ СТАНЦИИ

def bar(menu_win, info_win, map_win, stdscr, player_win):
	visitors, acts = d_g.general("Бар")
	info_win.clear()
	info_win.box()
	info_win.addstr(1, 2, "Текущие посетители: ")
	for i, item in enumerate(visitors):
		info_win.addstr(i + 3, 3, item)
	info_win.refresh()
				
	bar_acts = create_menu(menu_win, "Бар", acts)
	if bar_acts == "Назад":
		return space_station
	return bar

def docks(menu_win, info_win, map_win, stdscr, player_win):
	dock_menu = ["Взлететь...", "Осмотр кораблей", "Ремонт и Модификации"]
	selected = create_menu(menu_win, "Верфь", dock_menu)
	if selected == "Взлететь...":
		if random.random() < 0.50:
			event.event(stdscr, event.distress_call_event)
		return travel_menu

def black_market(menu_win, info_win, map_win, stdscr, player_win):
	def get_offer():
		info_win.clear()
		info_win.box()
		info_win.addstr(1, 2, str(random.randint(1, 19)))
		info_win.refresh()

	info_win.clear()
	info_win.box()
	info_win.addstr(1, 2, player.current_station["black_market_activity"][0])
	info_win.refresh()

	blackmarket_volumes = {
	"Отсутствует": 1,
	"В тени": 2,
	"Ведет дела": 3,
	"Открытая торговля": 4,
	"Черная станция": 5
	}	
	
	offer_amount = blackmarket_volumes[player.current_station["black_market_activity"][0]]
	offers = {}
	
	for i in range(offer_amount):
		offer = black_m_gen.create_offer()
		offers[str(offer["id"])] = offer
	print(offers, offers.keys())

	black_market_menu = create_menu(menu_win, "Черный рынок", list(offers.keys()), get_offer)
	if "груз" in black_market_menu:
		return space_station 

	return black_market

def save_poi(current_poi, data):
	folder = "poi"
	if not os.path.exists(folder):
		print("Ты нахуй папку удалил")
		os.mkdir(folder)
	filename = os.path.join(folder, current_poi + ".json")
	with open(filename, "w", encoding="utf-8") as file:
		json.dump(data, file, ensure_ascii=False, indent=4)	

def space_station(menu_win, info_win, map_win, stdscr, player_win):
    info_win.clear()
    info_win.box()
    info_win.addstr(1, 2, player.current_poi)
    info_win.refresh()
    
    name = os.path.join(poi_folder, f"{player.current_poi}.json")
    if os.path.exists(name):
        with open(name, "r", encoding="utf-8") as file:
            station = json.load(file)
            player.current_station = station
    else:
        station = station_gen.station_gen(player.current_system, player.current_poi)
        player.current_station = station

    save_poi(player.current_poi, station)

    departments = station["departments"]
    department = create_menu(menu_win, "Станция", departments)
    try:
        if department == "Бар":
            return bar
        if department == "Торговый терминал":
            economy.init(stdscr, station["economy"], station["economy_life"])
        if department == "Верфь":
            return docks
        if department == "Технические тоннели":
        	return black_market
    finally:
        save_poi(player.current_poi, station)


    return space_station

# КАРТА

def galaxy_map(menu_win, info_win, map_win, stdscr, player_win):
	global ingame_time

	gen.connections["Назад"] = "Назад"
	another_system = create_menu(menu_win, "В другую систему...", gen.connections[gen.current])
	if another_system == "Назад":
		return travel_menu
	else:
		distance = gen.get_distance(gen.current, another_system)
		info_win.clear()
		info_win.box()
		info_win.addstr(1, 2, "Полет к " + another_system + " займет " + str(distance) + " дней.")
		info_win.refresh()
		confirm = create_menu(menu_win, "Подверждение полета", ["Отправиться в путь...", "Отмена"])
		if confirm == "Отправиться в путь...":
			ingame_time.add_time(distance, "day")
			gen.current = another_system
			info_win.addstr(1, 2,"Вы находитесь в системе " + gen.current)
			map_generator(map_win)
			info_win.refresh()
		return travel_menu
	
	return galaxy_map

# ПЕРЕМЕЩЕНИЕ

def travel_menu(menu_win, info_win, map_win, stdscr, player_win):
	sys_gen.generate_system(gen.current)
	poi_list = sys_gen.system_info["ОБЪЕКТЫ"].copy()
	poi_list.append('Назад')
	poi_list.append('В другую систему...')
	travel = create_menu(menu_win, "Перемещение", poi_list)
	
	if travel == "Назад":	
		return gameplay

	elif travel == "В другую систему...":
		return galaxy_map

	elif "Космическая станция" in travel:
		player.current_poi = travel		
		return space_station

	return travel_menu

def ship_menu(menu_win, info_win, map_win, stdscr, player_win):
	menu = ["Вернуться за штурвал...", "Склад", "Каюты", "Осмотрется"]
	while True:
		choice = create_menu(menu_win, player.current_character["Шаттл"], menu)
		if choice == "Вернуться за штурвал...":
			return gameplay
		if choice == "Осмотрется":
			text = ["Коридоры шаттла освящаются тусклыми лампами.", "Вокруг тишина, кроме отдаленного гула генератора."]
			for i in range(len(text)):
				typewriter(info_win, text[i], i + 1, 2)
		if choice == "Склад":
			if player.current_character["current_ship"]["storage"] == {}:
				info_win.clear()
				info_win.box()
				info_win.addstr(1, 2, "На складе пусто")
				info_win.refresh()
			else:
				info_win.clear()
				info_win.box()
				counter = 1
				for key, value in player.current_character["current_ship"]["storage"].items():
					info_win.addstr(counter, 2, f"{key}: {value}")
					counter += 1
				info_win.refresh()

def receiver(menu_win, info_win, map_win, stdscr, player_win):

	def comms_info():
		info_win.clear()
		info_win.box()
		info_win.addstr(1, 2, "Текущий шаг: " + str(step) + " МГц")
		info_win.addstr(3, 2, "Текущий диапазон частоты: " + str(current_freq_range))
		info_win.addstr(5, 2, "Текущая частота: " + str(round(current_freq, 3)))
		signal_info()
		info_win.refresh()

	def signal_info():
		y = 6
		for signal in signals:
			distance = abs(current_freq - signal["freq"])
			sigma = 0.12
			quality = math.exp(-(distance ** 2) / (2 * sigma ** 2))
			if quality > 0.05:
				text = signal_corrupt(signal["text"],  quality)
				info_win.addstr(y, 2, f"{signal['freq']}: {text}")
				y += 1


	def signal_corrupt(signal, quality):
		result = ""
		for ch in signal:
			if ch == " ":
				result += " "
				continue
			if random.random() < quality:
				result += ch
			else:
				result += random.choice(string.ascii_letters)
		return result

	selected_freq = 0

	step = 0.1
	step = round(step, 3)

	current_freq = 0
	current_freq_range = 0	

	freq_range_dict = c.freq_range_dict
	signals = c.signals

	menu = ["Выключить приемник...", "Выбрать диапазон", "Настроить частоту"]
	while True:
		choice = create_menu(menu_win, "Приемник сигналов", menu, comms_info)
		if choice == "Выключить приемник...":
			return comms
		elif choice == "Выбрать диапазон":
			current_freq_range = create_menu(menu_win, "Диапазоны связи", list(freq_range_dict.keys()), comms_info)
			current_freq = (freq_range_dict[current_freq_range]["min_freq"] + freq_range_dict[current_freq_range]["max_freq"]) / 2
			info_win.refresh()
		elif choice == "Настроить частоту":
			while True:
				freq_menu = ["Вернуться к приемнику...", "Изменить шаг", "Увеличить", "Уменьшить"]
				freq_choice = create_menu(menu_win, "Настройка частоты", freq_menu, comms_info, selected = selected_freq)
				if freq_choice == "Изменить шаг":
					selected_freq = 1
					step = 0.01
				elif freq_choice == "Увеличить":
					selected_freq = 2
					current_freq += step
				elif freq_choice == "Уменьшить":
					selected_freq = 3
					current_freq -= step
				elif freq_choice == "Вернуться к приемнику...":
					break



	return receiver

def scanner(menu_win, info_win, map_win, stdscr, player_win):

	scan_data = player.current_system["active_shuttles"]
	info_win.clear()
	info_win.box()
	info_win.addstr(1, 2, f"Обнаруженно {len(scan_data)} сигнатур")
	info_win.refresh()

	menu = list(player.current_system["active_shuttles"].keys())
	for i in range(len(menu)):
		menu[i] = str(menu[i])
	menu.insert(0, "Назад...")
	print(menu)
	while True:
		choice = create_menu(menu_win, "Сканирование", menu)
		if choice == "Назад...":
			return comms
		else:
			while True:
				another_choice = ["Назад", "Связаться...", "Прочитать данные маяка"]
				aboba = create_menu(menu_win, choice, another_choice)
				if aboba == "Прочитать данные маяка":
					info_win.clear()
					info_win.box()
					info_win.addstr(1, 2, f"Это шаттл типа {scan_data[int(choice)]['type']}")
					info_win.addstr(3, 2, f"Капитан судна: {scan_data[int(choice)]["captain"]["name"]}")
					info_win.addstr(5, 2, f"Регистрационный номер: {scan_data[int(choice)]["registration"]}")
					info_win.refresh()
				elif aboba == "Связаться...":
					info_win.clear()
					info_win.box()
					typewriter(info_win, f"- Прием, это капитан судна {scan_data[int(choice)]["captain"]['name']}, чего вы хотите?", 1, 2)
					dialogue = ["Назад...", "Куда вы летите?", "Откуда ведете путь?", "Что везете?"]
					while True:
						yet_another_choice = create_menu(menu_win, scan_data[int(choice)]["captain"]['name'], dialogue)
						if yet_another_choice == "Назад...":
							break
						elif yet_another_choice == "Куда вы летите?":
							info_win.clear()
							info_win.box()
							typewriter(info_win, f"- Мы летим в {scan_data[int(choice)]["destination"]}", 1, 2)
						elif yet_another_choice == "Откуда ведете путь?":
							info_win.clear()
							info_win.box()
							typewriter(info_win, f"- Вылетили из {scan_data[int(choice)]["start"]}", 1, 2)
						elif yet_another_choice == "Что везете?":
							info_win.clear()
							info_win.box()
							typewriter(info_win, f"- У нас на борту только {scan_data[int(choice)]["transport"]["cargo"]}", 1, 2)
				elif aboba == "Назад":
					break

					info_win.refresh()
	return scanner

def comms(menu_win, info_win, map_win, stdscr, player_win):
	menu = ["Вернуться за штурвал...", "Запустить приемник", "Активировать сканер"]
	choice = create_menu(menu_win, "Связь", menu)
	if choice == "Вернуться за штурвал...":
		return gameplay
	elif choice == "Запустить приемник":
		return receiver
	elif choice == "Активировать сканер":
		return scanner
	return comms

# ГЕЙМПЛЕЙ

def gameplay(menu_win, info_win, map_win, stdscr, player_win):
		info_win.clear()
		info_win.box()
		info_win.addstr(1, 2,"Вы находитесь в системе " + gen.current)
		info_win.refresh()

		choice = create_menu(menu_win, "------------Voyager------------", gameplay_menu)
		player.current_system = sys_gen.generate_system(gen.current)
		poi_list = sys_gen.system_info["ОБЪЕКТЫ"] 
		
		if choice == "Перемещение":
			return travel_menu
		if choice == "Корабль":
			return ship_menu
		if choice == "Связь":
			return comms
		return gameplay

def player_info(player_win):
	global ingame_time

	player_win.clear()
	player_win.box()
	player_win.addstr(1, 2, "Имя: " + player.current_character["Имя"])
	player_win.addstr(2, 2, "Шаттл: " + player.current_character["Шаттл"])
	player_win.addstr(6, 2, "Дата: " + ingame_time.get_date())
	# дебаг
	player_win.addstr(3, 2, "Звезда: " + player.current_system["ЗВЕЗДА"])
	player_win.refresh()

def map_generator(map_win):
	gen.draw_map(map_win)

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

        for loan in player.current_character["debts"]:
        	debt_system.loan_payment(loan, ingame_time.get_date())

    def get_date(self):
        #Возвращает текущую игровую дату
        return self.current.strftime("%d.%m.%Y")

    def get_datetime(self):
        #Возвращает дату и время
        return self.current.strftime("%d.%m.%Y %H:%M")

ingame_time = GameTime()
# Главная функция НАЧАЛО ГЕЙМПЛЕЯ

def main_game(menu_win, info_win, map_win, stdscr, player_win):
	state = gameplay
	while True:
		player.current_system = sys_gen.generate_system(gen.current)
		map_generator(map_win)
		player_info(player_win)
		state = state(menu_win, info_win, map_win, stdscr, player_win)

# Мейн функция ДЛЯ МЕНЮ

def main(stdscr):

	curses.curs_set(0)

	stdscr.clear()

	height, width = stdscr.getmaxyx()

	menu_width = 35
	menu_height = height // 2

	menu_win = curses.newwin(
		height,
		menu_width,
		0,
		0
	)

	info_win = curses.newwin(
		height // 2,
		width - menu_width,
		0,
		menu_width
	)
	map_win = curses.newwin(
		height // 2,
		width // 2,
		menu_height,
		menu_width)

	player_win = curses.newwin(
		height // 2,
		width // 5,
		menu_height,
		width - menu_width + 10)

	menu_win.keypad(True)

	while True:

		info_win.clear()
		info_win.box()
		info_win.addstr(1, 2, "Информация")
		info_win.refresh()

		action = create_menu(
			menu_win,
			"Главное меню",
			main_menu
		)

		if action == "Выход":
			break

		elif action == "Новая игра":
			new_game(menu_win, info_win, map_win, stdscr, player_win)

		elif action == "Загрузка":
			info_win.clear()
			info_win.box()
			info_win.addstr(1, 2, "Пока не реализовано")
			info_win.refresh()
			info_win.getch()

		elif action == "Настройки":
			info_win.clear()
			info_win.box()
			info_win.addstr(1, 2, "Пока не реализовано")
			info_win.refresh()
			info_win.getch()
		elif action == "Скачать стиллер":
			confirm = ["Очень", "Не чето не хочу"]
			stiller = create_menu(menu_win, "Вы точно хотите скачать вирус?", confirm)



curses.wrapper(main)