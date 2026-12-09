
#старый оригинальный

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


# старый адаптированный под размеры окна


def main(stdscr):
    global active_enemies, logs, battle_ui, battle_data

    # Получаем реальные размеры терминала
    term_height, term_width = stdscr.getmaxyx()

    # Базовые размеры интерфейса
    height, width = 12, 25

    # Минимальные размеры терминала
    min_height, min_width = 12, 60

    # Если терминал слишком маленький — используем доступное пространство
    height = min(height, max(6, term_height - 4))
    width = min(width, max(10, (term_width - 8) // 3))

    # Размеры основных окон
    battle_height = height + 1
    battle_width = width

    control_height = height + 1
    control_width = width

    log_height = height * 2 + 1
    log_width = width * 2 + 16

    player_height = height
    player_width = width * 2

    # Проверяем возможность размещения интерфейса
    if term_height < min_height or term_width < min_width:
        stdscr.clear()
        stdscr.addstr(0, 0,f"Увеличьте размер терминала: минимум {min_width}x{min_height}")
        stdscr.refresh()
        return render_state

    # Координаты окон
    battle_y, battle_x = 2, 2

    control_y = 2
    control_x = battle_x + battle_width

    log_y = 2
    log_x = control_x + control_width

    player_y = height + 3
    player_x = 2

    # Создание окон
    battle_screen = curses.newwin(battle_height, battle_width,battle_y, battle_x)

    control_border = curses.newwin(control_height, control_width,control_y, control_x)
    control_screen = control_border.derwin(control_height - 2,control_width - 2,1, 1)

    log_border = curses.newwin(log_height, log_width,log_y, log_x)
    log_screen = log_border.derwin(log_height - 2,log_width - 2,1, 1)

    player_border = curses.newwin(player_height, player_width,player_y, player_x)
    player_screen = player_border.derwin(max(1, player_height - 2),max(1, player_width - 2),1, 1)

    # Настройки curses
    curses.curs_set(0)
    control_screen.keypad(True)

    # Сохраняем интерфейс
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

    # Начало боя
    add_log("=== Начало боя ===")
    create_enemy(2, height - 1, width - 1)

    return render_state


# новый под фулл скрин

def main(stdscr):
    global active_enemies, logs, battle_ui, battle_data

    # Размер терминала
    term_height, term_width = stdscr.getmaxyx()

    # Минимальный размер терминала
    min_height, min_width = 20, 60

    if term_height < min_height or term_width < min_width:
        stdscr.clear()
        stdscr.addstr(0, 0,f"Минимальный размер терминала: {min_width}x{min_height}")
        stdscr.refresh()
        return render_state

    # Общие отступы
    margin = 1
    gap = 1

    # Доступное пространство
    available_width = term_width - margin * 2 - gap
    available_height = term_height - margin * 2 - gap

    # Распределение ширины
    left_width = int(available_width * 0.58)
    right_width = available_width - left_width

    # Распределение высоты
    height = int(available_height * 0.62)
    bottom_height = available_height - height

    # Размеры игровой области
    width = left_width

    # Координаты верхнего ряда
    battle_y = margin
    battle_x = margin

    log_y = margin
    log_x = margin + left_width + gap

    # Координаты нижнего ряда
    player_y = margin + height + gap
    player_x = margin

    control_y = player_y
    control_x = log_x

    # Игровое поле
    battle_screen = curses.newwin(height, width,battle_y, battle_x)

    # Панель журнала
    log_border = curses.newwin(height, right_width,log_y, log_x)
    log_screen = log_border.derwin(height - 2,right_width - 2,1, 1)

    # Панель игрока
    player_border = curses.newwin(bottom_height, left_width,player_y, player_x)
    player_screen = player_border.derwin(bottom_height - 2,left_width - 2,1, 1)

    # Панель управления
    control_border = curses.newwin(bottom_height, right_width,control_y, control_x)
    control_screen = control_border.derwin(bottom_height - 2,right_width - 2,1, 1)

    # Настройки curses
    curses.curs_set(0)
    control_screen.keypad(True)

    # Сохранение интерфейса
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

    # Начало боя
    add_log("=== Начало боя ===")
    create_enemy(2, height - 1, width - 1)

    return render_state
