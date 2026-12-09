import networkx as nx

WIDTH = 80
HEIGHT = 24

galaxy = nx.Graph()

# -------------------------------------------------
# Координаты звезд на "экране"
# -------------------------------------------------

stars = {
    "Sol": (38, 12),
    "Alpha": (56, 10),
    "Proxima": (54, 14),
    "Barnard": (20, 15),
    "Wolf359": (32, 7),
    "Sirius": (48, 3),
    "Ross154": (58, 19),
    "Ross248": (38, 21),
    "Lalande": (12, 8),
    "Luyten": (59, 13),
}

for name, (x, y) in stars.items():
    galaxy.add_node(name, x=x, y=y)

edges = [
    ("Sol", "Alpha"),
    ("Sol", "Barnard"),
    ("Sol", "Wolf359"),
    ("Wolf359", "Sirius"),
    ("Wolf359", "Alpha"),
    ("Alpha", "Proxima"),
    ("Alpha", "Ross154"),
    ("Barnard", "Ross248"),
    ("Barnard", "Lalande"),
    ("Sirius", "Luyten"),
]

galaxy.add_edges_from(edges)


# -------------------------------------------------
# Экран
# -------------------------------------------------

screen = [[" " for _ in range(WIDTH)] for _ in range(HEIGHT)]


# -------------------------------------------------
# Рисование линии
# -------------------------------------------------

def draw_line(x1, y1, x2, y2):

    dx = x2 - x1
    dy = y2 - y1

    steps = max(abs(dx), abs(dy))

    for i in range(steps + 1):

        t = i / steps

        x = round(x1 + dx * t)
        y = round(y1 + dy * t)

        if screen[y][x] != " ":
            continue

        if abs(dx) > abs(dy):
            screen[y][x] = "-"
        elif abs(dy) > abs(dx):
            screen[y][x] = "|"
        else:
            if (dx > 0 and dy > 0) or (dx < 0 and dy < 0):
                screen[y][x] = "\\"
            else:
                screen[y][x] = "/"


# -------------------------------------------------
# Рисуем маршруты
# -------------------------------------------------

for a, b in galaxy.edges:

    x1 = galaxy.nodes[a]["x"]
    y1 = galaxy.nodes[a]["y"]

    x2 = galaxy.nodes[b]["x"]
    y2 = galaxy.nodes[b]["y"]

    draw_line(x1, y1, x2, y2)


# -------------------------------------------------
# Текущая система
# -------------------------------------------------

current = "Sol"


# -------------------------------------------------
# Рисуем звезды
# -------------------------------------------------

for star in galaxy.nodes:

    x = galaxy.nodes[star]["x"]
    y = galaxy.nodes[star]["y"]

    symbol = "*"

    if star == current:
        symbol = "X"
    else:
        symbol = "*"

    screen[y][x] = symbol

    # название справа
    for i, ch in enumerate(star):
        if x + 2 + i < WIDTH:
            screen[y][x + 2 + i] = ch


# -------------------------------------------------
# Вывод
# -------------------------------------------------

while True:
    for row in screen:
        print("".join(row))

    print("\nТекущая система:", current)
    print("Доступные прыжки:")

    for star in galaxy.neighbors(current):
        print(" •", star)

    next_star = input("Укажите место назначения: ")
    if next_star in stars:
        if (current, next_star) in edges or (next_star, current) in edges:
            current = next_star
