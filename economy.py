import curses
import random
import time

from copy import deepcopy

import economy_items as data
import player


def generate_items(station_info):
    station_type = station_info["station_type"][0]
    station_class = station_info["station_class"][0]
    amount = 1
    print(station_class, station_type)

    if station_class == "Малая":
        amount = 2
    elif station_class == "Средняя":
        amount = 4
    elif station_class == "Крупная":
        amount = 6
    elif station_class == "Центральная":
        amount = 8

    if station_type == "Торговая":
        listochek = data.base_items + random.sample(data.mining_items, amount // 2)
    elif station_type == "Промышленная":
        listochek = data.base_items + random.sample(data.smelting_items, amount) + random.sample(data.rare_smelting_items, amount // 2) + random.sample(data.exotic_smelting_items, 1)
    elif station_type == "Добывающая":
        listochek = data.base_items + random.sample(data.mining_items, amount) + random.sample(data.rare_mining_items, amount // 2) + random.sample(data.exotic_mining_items, 1)
    elif station_type == "Логистическая":
        listochek = data.base_items + random.sample(data.mining_items, amount) + random.sample(data.rare_mining_items, amount // 2) + random.sample(data.smelting_items, amount) + random.sample(data.rare_smelting_items, amount // 2)
    
    items_station = { item:deepcopy(data.item_stats[item]) for item in listochek}

    items_life = {name: item["life"] for name, item in items_station.items()}
    
    return items_station, items_life

def price_change(base_price, demand, amount, max_amount):
    DEMAND_MIN = 0.5
    DEMAND_MAX = 1.5

    STOCK_MIN = 0.5
    STOCK_MAX = 1.5
    
    def lerp(a, b, t):
        return a + (b - a) * t
    
    amount_ratio = amount / max_amount

    k_demand = lerp(DEMAND_MIN, DEMAND_MAX, demand)
    k_amount = lerp(STOCK_MAX, STOCK_MIN, amount_ratio)
    
    return int(base_price * k_demand * k_amount)

# СДЕЛАЙ ПО БРАТСКИ: Генерация поставок по категориям, еда/вода отдельно, базовые руды отдельно и типо того

def cargo_gen(items, shipments):
    goods = random.choice(list(items.keys()))
    shipment = {
        "company": "NORTHSTAR LOGISTICS",
        "from": "Zeta 91",
        "to": "Local Space Station",
        "cargo": {
            "goods": goods,
            "amount": int(items[goods]["max_amount"] * 0.15)
        },
        "time": random.randint(10, 60)

    }

    shipments.append(shipment)

def receive_shipment(items, shipment):
    goods = shipment["cargo"]["goods"]
    amount = shipment["cargo"]["amount"]
    if goods not in items:
        print(f"Станция не принимает товар: {goods}")
        return

    if (items[goods]["amount"] + amount) <= items[goods]["max_amount"]:
        items[goods]["amount"] += amount
    else:
        items[goods]["amount"] = items[goods]["max_amount"]
    print(f"Прибыла поставка: {goods} x{amount}")

spawn_timer = 5

def tick(items, life_left, shipments):
    # ПОСТАВКИ

    global spawn_timer
    spawn_timer -= 1
    if spawn_timer <= 0:
        if len(shipments) <= 5:
            cargo_gen(items, shipments)
            spawn_timer = 5

    delivered = []
    for shipment in shipments:
        shipment["time"] -= 1
        if shipment["time"] <= 0:
            delivered.append(shipment)
    for shipment in delivered:
        receive_shipment(items, shipment)
        shipments.remove(shipment)

    # ПОКУПКИ

    for name, item in items.items():
        if item["amount"] <= 0:
            continue
        if random.random() < item["demand"]:
            item["amount"] -= 1
    # ЦЕНА
        item["price"] = price_change(item["base_price"], item["demand"], item["amount"], item["max_amount"])


def draw_menu(win, title, options, selected):

    win.erase()
    win.box()

    win.addstr(1, 2, title)

    for i, option in enumerate(options):
        attr = curses.A_REVERSE if i == selected else curses.A_NORMAL
        win.addstr(i + 3, 2, option, attr)

    win.refresh()

def calculate_price(item, items):
    if item in items:
        return items[item]["price"]
    if item not in items:
        return data.item_stats[item]["price"]

def draw_sell(stdscr, items):

    def draw_sell_data(win, item):
        otstup = 2
        win.erase()
        win.box()

        if item == "Сходить нахуй":
            win.addstr(i + otstup, 2, "Ниче мы не купим")
        elif item == "Назад":
            pass
        else:
            win.addstr(1, 2, "Информация")
            price = calculate_price(item, items)
            amount = player.current_character["current_ship"]["storage"][item]
            win.addstr(i + otstup, 2, f"{item:<18}")
            win.addstr(i + otstup, 22, f"Кол-во: {amount}")
            win.addstr(i + otstup, 33, f"Купим за: {price}")
        win.refresh()

    h, w = stdscr.getmaxyx()

    root_h = h - 2
    root_w = w - 2
    root_y = 1
    root_x = 1

    menu_width = 35

    storage_win = curses.newwin(root_h, menu_width, 2, 2)
    storage_data_win = curses.newwin(root_h, 81, 2, 37)
    
    storage_win.keypad(True)

    if player.current_character["current_ship"]["storage"] == {}:
        options = ["Сходить нахуй"]
    else:
        options = list(player.current_character["current_ship"]["storage"].keys())
        options.append("Назад")
    
    selected = 0

    while True:
        storage_win.erase()
        storage_win.box()

        for i, option in enumerate(options):
            attr = curses.A_REVERSE if i == selected else curses.A_NORMAL
            storage_win.addstr(2 + i, 2, option, attr)

        storage_win.refresh()
        storage_data_win.refresh()

        draw_sell_data(storage_data_win, options[selected])

        key = storage_win.getch()
        if options[selected] == "Сходить нахуй":
            storage_data_win.addstr(2, 2, "Тут очень пусто...")

        if key in (10, 13, curses.KEY_ENTER):
            if options[selected] == "Сходить нахуй":
                break
            elif options[selected] == "Назад":
                break
            else:
                # ЛОГИКА ПРОДАЖИ
                if player.current_character["current_ship"]["storage"][options[selected]] != 0:
                    price = calculate_price(options[selected], items)
                    player.current_character["current_ship"]["storage"][options[selected]] -= 1
                    if options[selected] in items:
                        items[options[selected]]["amount"] += 1
                    else:
                        items[options[selected]] = data.item_stats[options[selected]]
                        items[options[selected]]['amount'] = 1
                    player.money += price
                    print(player.money)
                else:
                    del player.current_character["current_ship"]["storage"][options[selected]]
                    break
        if key == curses.KEY_UP:
            selected = (selected - 1) % len(options)

        elif key == curses.KEY_DOWN:
            selected = (selected + 1) % len(options)
        
        elif key == 27:
            break

    del storage_win

def draw_data(win, items):

    win.erase()
    win.box()

    win.addstr(1, 2, "Информация")

    for i, name in enumerate(items):

        item = items[name]

        win.addstr(i + 3, 2, f"{name:<18}")
        win.addstr(i + 3, 22, f"Цена: {item['price']:3}")
        win.addstr(i + 3, 35, f"Кол-во: {item['amount']:3}")

    win.refresh()


def selected_item(stdscr, item, items):
    curses.echo()
    h, w = stdscr.getmaxyx()

    win = curses.newwin(8, 50, h // 2 - 4, w // 2 - 15)
    win.keypad(True)

    options = ["Купить", "История цены", "Назад"]
    selected = 0

    while True:

        win.erase()
        win.box()

        text = item + " - " + "Цена: " + str(items[item]["price"]) + " | " + "Кол-во: " + str(items[item]["amount"])

        win.addstr(1, 2, text)

        for i, option in enumerate(options):

            attr = curses.A_REVERSE if i == selected else curses.A_NORMAL
            win.addstr(3 + i, 2, option, attr)

        win.refresh()
        key = win.getch()

        if key in (10, 13, curses.KEY_ENTER):
            if options[selected] == "Купить":
                win.addstr(2, 2, "Введите желаемое кол-во: ")
                amount = win.getstr(2, 27, 4).decode("utf-8")
                win.refresh()
                if player.money >= (int(amount) * int(items[item]["price"])):
                    if int(amount) > items[item]["amount"]:
                        amount = items[item]["amount"]
                    if item in player.current_character["current_ship"]["storage"]:
                        player.current_character["current_ship"]["storage"][item] += int(amount)
                    else:
                        player.current_character["current_ship"]["storage"][item] = int(amount)
                    print(player.current_character["current_ship"]["storage"])
                    items[item]["amount"] -= int(amount)
                    player.money -= int(items[item]["price"] * int(amount))
                else:
                    win.addstr(2, 2, "Вы не можете себе это позволить")
            elif options[selected] == "Назад":
                break
        if key == curses.KEY_UP:
            selected = (selected - 1) % len(options)
        elif key == curses.KEY_DOWN:
            selected = (selected + 1) % len(options)
        elif key == 27:
            break

    del win
    curses.noecho()

def init(stdscr, station_items, station_life):
    curses.curs_set(0)

    height, width = stdscr.getmaxyx()

    # Отступы от краёв
    root_h = height - 2
    root_w = width - 2
    root_y = 1
    root_x = 1

    # Главное окно
    root_win = curses.newwin(
        root_h,
        root_w,
        root_y,
        root_x
    )

    root_win.keypad(True)
    root_win.box()

    menu_width = 35

    # Дочерние окна внутри root_win
    option_win = root_win.derwin(root_h - 2, menu_width, 1, 1)

    data_win = root_win.derwin(root_h - 2, root_w - menu_width - 2, 1, menu_width + 1)

    option_win.keypad(True)
    option_win.timeout(20)


    items = station_items # ОЧЕНЬ ВАЖНО, ТУТ СЛОВАРИ ЭКОНОМИКИ СТАНЦИИ СТАНОВИТСЯ  МЕСТНЫМ ДЛЯ ОБРАБОТКИ
    life_left = station_life # ОЧЕНЬ ВАЖНО, ТУТ СЛОВАРИ ЭКОНОМИКИ СТАНЦИИ СТАНОВИТСЯ  МЕСТНЫМ ДЛЯ ОБРАБОТКИ
    shipments = []

    keys = list(items.keys())
    if "Продать" not in keys:
        keys.append(" ")
        keys.append("Продать")
        keys.append("Выйти / Нажмите Q")

    selected = 0
    last_tick = time.time()

    knopka_eblana = 0

    sell_status = False

    while True:
        now = time.time()

        if now - last_tick >= 0.5:
            tick(items, life_left, shipments)
            last_tick = now

        key = option_win.getch()

        if key == curses.KEY_UP:
            selected = (selected - 1) % len(keys)

        elif key == curses.KEY_DOWN:
            selected = (selected + 1) % len(keys)

        elif key in (10, 13):
            if keys[selected] == " ":
                knopka_eblana += 1
            elif keys[selected] == "Продать":
                draw_sell(root_win, items)
            elif keys[selected] == "Выйти / Нажмите Q":
                break
            else:
                selected_item(root_win, keys[selected], items)

        elif key in (27, ord("q"), ord("Q")):
            break

        title = "= РЫНОК = | Ваш баланс: " + str(player.money)

        draw_menu(option_win, title, keys, selected)

        draw_data(data_win, items)

        # Обновление окон
        root_win.noutrefresh()
        option_win.noutrefresh()
        data_win.noutrefresh()
        curses.doupdate()

        time.sleep(0.02)

