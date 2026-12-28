# voyager

**RU:** Терминальная космическая симуляция на Python — боевая система, генераторы мира и экономика, всё в консоли.

**EN:** A terminal space simulation in Python — combat system, world generators and economy, all in the console.

> Статус: **WIP** (в разработке). Персональный проект, многое пока не работает.

---

## Русский

### О проекте

`voyager` — небольшая личная игра для терминала (CLI), написанная на Python с использованием `curses`. Проект находится в активной разработке: часть систем готова, часть — в работе.

На данный момент есть две точки входа:

- **основная игра** — генерация галактики/систем, экономика, NPC, меню (файл `game.py`);
- **демо боевой системы** — пошаговый бой с выбором цели и зоны тела, баллистикой и ранами (файл `battle_state.py`).

### Требования

- **Python 3.12 или новее**.
- Windows: модуль `curses` ставится отдельным пакетом `windows-curses` (подробности ниже).

### Установка

1. Склонируйте репозиторий.
2. Запустите установщик зависимостей:

   ```bash
   python build.py
   ```

   Скрипт `build.py` проверит версию Python и автоматически установит все необходимые пакеты через `pip`. Окно консоли останется открытым до нажатия Enter.

### Запуск

```bash
python game.py          # основная игра
python battle_state.py  # демо боевой системы
```

### Зависимости

`build.py` устанавливает:

- `networkx` — графы для генерации галактики и систем;
- `python-dateutil` — работа с датами;
- `windows-curses` — только для Windows (на Linux/macOS `curses` входит в стандартную библиотеку).

Описание боевой системы и устройства проекта — в файле [project_context.md](project_context.md).

---

## English

### About

`voyager` is a small personal terminal (CLI) game written in Python with `curses`. The project is a work in progress: some systems are done, others are still under development.

Two entry points currently exist:

- **main game** — galaxy/system generation, economy, NPCs, menus (`game.py`);
- **combat system demo** — turn-based combat with target/body-part selection, ballistics and wounds (`battle_state.py`).

### Requirements

- **Python 3.12 or newer** (the code uses f-string syntax available since 3.12).
- Windows: the `curses` module is installed separately via the `windows-curses` package (see below).

### Installation

1. Clone the repository.
2. Run the dependency installer:

   ```bash
   python build.py
   ```

   `build.py` checks the Python version and automatically installs all required packages via `pip`. The console window stays open until you press Enter.

### Launch

```bash
python game.py          # main game
python battle_state.py  # combat system demo
```

### Dependencies

`build.py` installs:

- `networkx` — graphs for galaxy and system generation;
- `python-dateutil` — date handling;
- `windows-curses` — Windows only (on Linux/macOS `curses` is part of the standard library).
