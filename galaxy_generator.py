import curses
import networkx as nx
import random
# ------------------------------------

galaxy = nx.Graph()

star_names = [
    "Sirius", "Canopus", "Alpha Centauri", "Rigil Kentaurus", "Toliman",
    "Arcturus", "Vega", "Capella", "Rigel", "Procyon",
    "Achernar", "Betelgeuse", "Hadar", "Altair", "Acrux",
    "Aldebaran", "Antares", "Spica", "Pollux", "Fomalhaut",
    "Deneb", "Mimosa", "Regulus", "Adhara", "Shaula",
    "Castor", "Gacrux", "Bellatrix", "Elnath", "Miaplacidus",
    "Alnilam", "Alnair", "Alnitak", "Alioth", "Dubhe",
    "Mirfak", "Wezen", "Sargas", "Kaus Australis", "Avior",
    "Alkaid", "Menkalinan", "Atria", "Alhena", "Peacock",
    "Polaris", "Mirzam", "Alphard", "Hamal", "Diphda",
    "Menkent", "Rasalhague", "Kochab", "Saiph", "Nunki",
    "Alpheratz", "Mirach", "Markab", "Scheat", "Algenib",
    "Enif", "Sadalmelik", "Sadalsuud", "Denebola", "Vindemiatrix",
    "Zubenelgenubi", "Zubeneschamali", "Algieba", "Algol", "Rasalgethi",
    "Caph", "Shedar", "Navi", "Segin", "Ruchbah",
    "Almach", "Alcyone", "Atlas", "Electra", "Maia",
    "Merope", "Taygeta", "Celaeno", "Sterope", "Pleione",
    "Maasym", "Sabik", "Unukalhai", "Cebalrai", "Yed Prior",
    "Yed Posterior", "Izar", "Muphrid", "Nekkar", "Merak",
    "Phecda", "Megrez", "Talitha", "Tania Australis", "Tania Borealis",
    "Phad", "Alcor", "Cor Caroli", "Vindemiatrix", "Suhail",
    "Naos", "Aspidiske", "Aludra", "Rasalas", "Kitalpha",
    "Tarazed", "Alshain", "Deneb Algedi", "Nashira", "Dabih",
    "Rotanev", "Sualocin", "Ankaa", "Alderamin", "Errai",
    "Kurhah", "Furud", "Alzirr", "Zaurak", "Cursa",
    "Mintaka", "Hatysa", "Meissa", "Propus", "Thuban",
    "Eltanin", "Rastaban", "Grumium", "Kuma", "Edasich",
    "Kornephoros", "Marfik", "Ain", "Prima Hyadum", "Secunda Hyadum",
    "Ain al Rami", "Botein", "Sheratan", "Mesarthim", "Revati",
    "Acamar", "Beid", "Keid", "Omicron2 Eridani", "Zibal",
    "Canopus B", "Ran", "Baten Kaitos", "Alrescha", "Torcular",
    "Gienah", "Algorab", "Kraz", "Minkar", "Azelfafage",
    "Muscida", "Praecipua", "Giausar", "Sadr", "Albireo",
    "Fawaris", "Rukh", "Kepler-22", "Kepler-62", "Kepler-452",
    "TRAPPIST-1", "Teegarden's Star", "Barnard's Star", "Luyten's Star",
    "Kapteyn's Star", "Wolf 359", "Lalande 21185", "Ross 128",
    "61 Cygni", "70 Ophiuchi", "Gliese 667", "Gliese 581",
    "Tau Ceti", "Epsilon Eridani", "Sigma Draconis", "Delta Pavonis",
    "Beta Hydri", "Gamma Cephei", "Chi Draconis", "Pi Mensae",
    "HD 189733", "HD 209458", "HD 40307", "HD 85512",
    "HD 69830", "HD 10180", "HD 20794", "HD 40307",
    "UY Scuti", "VY Canis Majoris", "NML Cygni", "Mu Cephei",
    "VV Cephei", "RW Cephei", "WOH G64", "Stephenson 2-18",
    "P Cygni", "Eta Carinae", "R136a1", "WR 102ka",
    "Sher 25", "AG Carinae", "S Doradus", "R Coronae Borealis",
    "T Coronae Borealis", "R Leporis", "Chi Cygni", "Mira",
    "Omicron Ceti", "Zeta Ophiuchi", "Gamma Velorum", "Alsephina",
    "Mahasim", "Bharani", "Chara", "Diadem", "Felis",
    "Lucida Anseris", "Intercrus", "Jabbah", "Lesath", "Maasym"
]

stars = {}

count = random.randint(3, 7)
selected_names = random.sample(star_names, count)

min_distance = 5
min_distance2 = min_distance ** 2

for name in selected_names:
    while True:
        k = 2
        x = random.randint(2, 45)
        y = random.randint(2, 12)
        x = x - (x % k)
        y = y - (y % k)
        ok = True
        for sx, sy in stars.values():
            if (x - sx) ** 2 + (y - sy) ** 2 < min_distance2:
                ok = False
                break

        if ok:
            stars[name] = (x, y)
            break

for name, pos in stars.items():
    galaxy.add_node(name, pos=pos)

zalupa = list(stars.keys())
edges = set()

for star in zalupa:
    count = random.randint(1, min(1, len(zalupa) - 1))

    others = [s for s in zalupa if s != star]

    neighbours = random.sample(others, count)
    for neighbour in neighbours:
        edge = tuple(sorted((star, neighbour)))
        edges.add(edge)

edges = list(edges) 

galaxy.add_edges_from(edges)

current = random.choice(list(stars.keys()))

connections = {}

for star in stars:
    connections[star] = []

for a, b in edges:
    connections[a].append(b)
    connections[b].append(a)

print(connections)
print(galaxy.nodes[current]["pos"])

def get_distance(current, proximate):
    x1, y1 = galaxy.nodes[current]["pos"]
    x2, y2 = galaxy.nodes[proximate]["pos"]

    distance_x = x2 - x1
    distance_y = y2 - y1

    final_distance =  max(abs(distance_x), abs(distance_y))
    return final_distance


def draw_line(win, x1, y1, x2, y2):

    dx = x2 - x1
    dy = y2 - y1

    steps = max(abs(dx), abs(dy))
    if steps == 0:
        return

    for i in range(steps + 1):

        x = round(x1 + dx * i / steps)
        y = round(y1 + dy * i / steps)

        if abs(dx) > abs(dy):
            ch = "-"
        elif abs(dy) > abs(dx):
            ch = "|"
        elif dx * dy > 0:
            ch = "\\"
        else:
            ch = "/"

        try:
            win.addch(y, x, ch)
        except curses.error:
            pass


def draw_map(win):

    win.erase()
    win.box()

    # линии

    for a, b in galaxy.edges:

        x1, y1 = galaxy.nodes[a]["pos"]
        x2, y2 = galaxy.nodes[b]["pos"]

        draw_line(win, x1, y1, x2, y2)

    # звезды

    for star in galaxy.nodes:

        x, y = galaxy.nodes[star]["pos"]

        symbol = "X" if star == current else "*"

        try:
            win.addstr(y, x, symbol)
            win.addstr(y, x + 2, star)
        except curses.error:
            pass

    win.refresh()


def draw_info(win):

    win.erase()
    win.box()

    win.addstr(1, 2, f"Система: {current}")

    win.addstr(3, 2, "Прыжки:")

    row = 5

    for s in galaxy.neighbors(current):
        win.addstr(row, 4, s)
        row += 1

    win.refresh()


def main(stdscr):

    curses.curs_set(0)

    h, w = stdscr.getmaxyx()

    map_win = curses.newwin(h - 2, w - 30, 0, 0)

    while True:

        draw_map(map_win)