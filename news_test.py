import curses
import time

text = " ACHTUNG!!! РАКЕТА ЛЕТИТ НАМ ПИЗДЕЦ!!!"

def main(stdscr):
    curses.curs_set(0)
    width = curses.COLS

    while True:
        for i in range(len(text)):
            stdscr.clear()
            display = text[i:] + text[:i]
            stdscr.addstr(0, 0, display[:width])
            stdscr.refresh()
            time.sleep(0.1)

curses.wrapper(main)