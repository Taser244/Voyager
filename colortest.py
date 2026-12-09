import curses

def main(stdscr):
    curses.curs_set(0)
    stdscr.clear()

    if not curses.has_colors():
        stdscr.addstr(0, 0, "Цвета не поддерживаются.")
        stdscr.refresh()
        stdscr.getch()
        return

    curses.start_color()
    curses.use_default_colors()

    # В Windows Terminal обычно доступно 256 цветов
    max_colors = min(curses.COLORS, curses.COLOR_PAIRS - 1)
    
    stdscr.addstr(1, 2, f"=== ТЕСТ ВСЕЙ ПАЛИТРЫ (Доступно цветов: {curses.COLORS}) ===", curses.A_BOLD)
    stdscr.addstr(2, 2, "Вывод единиц (1) во всех доступных цветах:")

    start_y = 4
    start_x = 2
    max_y, max_x = stdscr.getmaxyx()

    current_x = start_x
    current_y = start_y

    for color_id in range(max_colors):
        # Создаем пару: Цвет текста = color_id, Фон = стандартный (-1)
        # ID пары не может быть 0 (это системный белый на черном), поэтому берем color_id + 1
        pair_id = color_id + 1
        try:
            curses.init_pair(pair_id, color_id, -1)
            
            # Печатаем единицу '1' в текущем цвете
            stdscr.addstr(current_y, current_x, "1", curses.color_pair(pair_id))
            
            # Сдвигаем курсор вправо для следующей цифры
            current_x += 1
            
            # Если строка заполнилась, переносим на следующую
            if current_x >= max_x - 2:
                current_x = start_x
                current_y += 1
                
            # Если экран закончился, останавливаем вывод
            if current_y >= max_y - 2:
                break
        except curses.error:
            # Некоторые старые консоли могут выдать ошибку на слишком больших ID
            continue

    stdscr.addstr(current_y + 2, start_x, "Нажмите любую клавишу для выхода...", curses.A_BLINK)
    stdscr.refresh()
    stdscr.getch()

if __name__ == "__main__":
    curses.wrapper(main)