
import curses
import random
import math

# Размер игрового поля
WIDTH = 50
HEIGHT = 25

# Радиус видимости игрока
VISION_RADIUS = 12

WALL_CHANCE = 0.15


def generate_map():
    """Генерирует игровое поле со случайными стенами."""
    field = [
        ['.' for _ in range(WIDTH)]
        for _ in range(HEIGHT)
    ]

    for y in range(HEIGHT):
        for x in range(WIDTH):
            if random.random() < WALL_CHANCE:
                field[y][x] = 'L'

    # Случайная позиция игрока
    player_x = random.randint(0, WIDTH - 1)
    player_y = random.randint(0, HEIGHT - 1)

    # Игрок не может появиться внутри стены
    field[player_y][player_x] = 'P'

    return field, player_x, player_y


def line_of_sight(x0, y0, x1, y1, field):
    """
    Проверяет, видна ли конечная точка из начальной.
    Используется алгоритм Брезенхэма.
    """

    dx = abs(x1 - x0)
    dy = abs(y1 - y0)

    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1

    err = dx - dy

    x, y = x0, y0

    while True:
        # Достигли целевой клетки
        if x == x1 and y == y1:
            return True

        # Стена блокирует обзор, но сама остается видимой
        if (x, y) != (x0, y0) and field[y][x] == 'L':
            return False

        e2 = 2 * err

        if e2 > -dy:
            err -= dy
            x += sx

        if e2 < dx:
            err += dx
            y += sy


def calculate_visibility(field, px, py):
    """Вычисляет видимые клетки."""

    visible = set()

    for y in range(HEIGHT):
        for x in range(WIDTH):

            # Ограничиваем радиус видимости
            distance = math.sqrt(
                (x - px) ** 2 + (y - py) ** 2
            )

            if distance > VISION_RADIUS:
                continue

            # Проверяем наличие прямой видимости
            if line_of_sight(px, py, x, y, field):
                visible.add((x, y))

    return visible


def draw_screen(stdscr, field, px, py, visible):
    """Отрисовывает игровое поле."""

    stdscr.clear()

    for y in range(HEIGHT):
        for x in range(WIDTH):

            if (x, y) in visible:
                char = field[y][x]
            else:
                char = ' '

            stdscr.addch(y, x, char)

    stdscr.addstr(
        HEIGHT + 1,
        0,
        f"Player: ({px}, {py}) | "
        f"Vision radius: {VISION_RADIUS}"
    )

    stdscr.addstr(
        HEIGHT + 2,
        0,
        "R - regenerate map | Q - quit"
    )

    stdscr.refresh()


def main(stdscr):
    curses.curs_set(0)

    # Инициализация цветовой схемы
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)

    while True:

        field, px, py = generate_map()

        visible = calculate_visibility(
            field, px, py
        )

        while True:

            draw_screen(
                stdscr,
                field,
                px,
                py,
                visible
            )

            key = stdscr.getch()

            if key in (ord('q'), ord('Q')):
                return

            elif key in (ord('r'), ord('R')):
                break


if __name__ == "__main__":
    curses.wrapper(main)
