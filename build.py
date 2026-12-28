"""Установщик зависимостей voyager.

Запуск: python build.py

Скрипт проверяет версию Python, затем через pip устанавливает пакеты,
необходимые для работы основной игры и демо боевой системы.
Уже доступные модули пропускаются — повторный запуск безопасен.
"""

import os
import platform
import subprocess
import sys

# Проект использует синтаксис f-строк (PEP 701), которому нужен Python 3.12+.
MIN_PYTHON = (3, 12)

# (имя пакета в pip, имя модуля для импорта)
DEPENDENCIES = [
    ("networkx", "networkx"),
    ("python-dateutil", "dateutil"),
]

# На Windows модуль curses не входит в стандартную библиотеку.
if os.name == "nt":
    DEPENDENCIES.append(("windows-curses", "curses"))


def check_python():
    if sys.version_info < MIN_PYTHON:
        print(
            f"Ошибка: требуется Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+, "
            f"установлен {platform.python_version()}."
        )
        sys.exit(1)
    print(
        f"Python {platform.python_version()} — подходит "
        f"(нужно {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+)."
    )


def check_pip():
    result = subprocess.run(
        [sys.executable, "-m", "pip", "--version"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print("Ошибка: pip не найден. Установите pip и повторите запуск.")
        if result.stderr:
            print(result.stderr.strip())
        sys.exit(1)


def is_importable(module):
    """Проверяет, импортируется ли модуль в текущем интерпретаторе."""
    result = subprocess.run(
        [sys.executable, "-c", f"import {module}"],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def install(package):
    print(f"\n>>> Установка {package} ...")
    result = subprocess.run([sys.executable, "-m", "pip", "install", package])
    if result.returncode != 0:
        print(f"Не удалось установить {package}.")
        return False
    return True


def main():
    print("=== voyager: установка зависимостей ===\n")
    check_python()
    check_pip()

    failed = []
    for package, module in DEPENDENCIES:
        # Если модуль уже доступен — ставить ничего не нужно.
        if is_importable(module):
            print(f"- {package}: уже установлен, пропускаем.")
            continue
        if not install(package) or not is_importable(module):
            failed.append(package)

    print("\n" + "=" * 44)
    if failed:
        print("Не удалось подготовить: " + ", ".join(failed))
        print("Попробуйте установить вручную: pip install " + " ".join(failed))
        if "windows-curses" in failed:
            print(
                "\nПодсказка: пакет windows-curses может не поддерживать "
                f"вашу версию Python ({platform.python_version()}). "
                "Попробуйте Python 3.12–3.13 или установите колесо вручную."
            )
        sys.exit(1)

    print("Все зависимости готовы. Можно запускать:")
    print("  Основная игра:  python game.py")
    print("  Демо боя:       python battle_state.py")


if __name__ == "__main__":
    exit_code = 0
    try:
        main()
    except SystemExit as exc:
        exit_code = exc.code if isinstance(exc.code, int) else 1
    finally:
        # Чтобы окно консоли не закрывалось сразу при запуске двойным кликом.
        if sys.stdin.isatty():
            try:
                input("\nНажмите Enter для выхода...")
            except EOFError:
                pass
    sys.exit(exit_code)
