import curses
import player

distress_call_event = {
    "start": "signal_start",
    "nodes": {
        "signal_start": {
            "text": "Прие... Меня кт... ...ышит? Мне нуж... ...омощь! Коорд... ...теряю...",
            "choices": [
                {
                    "text": "Связаться с источником",
                    "next": "signal_answer"
                },
                {
                    "text": "Просканировать источник сигнала",
                    "next": "signal_scan"
                },
                {
                    "text": "Проигнорировать сигнал",
                    "next": "signal_ignored"
                }
            ]
        },

        "signal_scan": {
            "text": "Сканер фиксирует старый гражданский шаттл. Корпус сильно поврежден, слабый аварийный маяк продолжает передачу. Других активных источников энергии не обнаружено.",
            "choices": [
                {
                    "text": "Подлететь ближе",
                    "next": "signal_answer"
                },
                {
                    "text": "Проигнорировать сигнал",
                    "next": "signal_ignored"
                }
            ]
        },

        "signal_answer": {
            "text": "Вы направляетесь к источнику сигнала. Подлетая ближе вы замечаете разбитый шаттл. Вокруг медленно дрейфуют сотни обломков, контейнеров и обрывков теплоизоляции. Аварийный маяк продолжает повторять одно и то же сообщение.",
            "choices": [
                {
                    "text": "Осмотреть шаттл",
                    "next": "shuttle_look"
                },
                {
                    "text": "Осмотреть обломки",
                    "next": "shuttle_debris_look"
                }
            ]
        },

        "shuttle_debris_look": {
            "text": "Большинство обломков бесполезны, однако среди них попадаются целые панели корпуса, разгерметизированные контейнеры и несколько личных вещей экипажа. На некоторых деталях заметны следы сильных ударов.",
            "choices": [
                {
                    "text": "Собрать все ценное",
                    "next": "debris_loot"
                },
                {
                    "text": "Осмотреть шаттл",
                    "next": "shuttle_look"
                },
                {
                    "text": "Вернуться к своему шаттлу",
                    "next": "shuttle_event_end"
                }
            ]
        },

        "debris_loot": {
            "text": "Вы тратите несколько минут собирая все, что пережило катастрофу. Большая часть груза уничтожена, но кое-что все еще может пригодиться.",
            "choices": [
                {
                    "text": "Продолжить осмотр",
                    "next": "shuttle_debris_look"
                }
            ]
        },

        "shuttle_look": {
            "text": "Шаттл тихо дрейфует с огромной дырой в обшивке. Носовая часть почти полностью разрушена. За лобовым стеклом неподвижно висит тело пилота, будто до последнего пытавшегося выйти на связь.",
            "choices": [
                {
                    "text": "Зайти через дыру",
                    "next": "shuttle_inside"
                },
                {
                    "text": "Осмотреть корпус",
                    "next": "shuttle_hull"
                },
                {
                    "text": "Осмотреться вокруг",
                    "next": "shuttle_debris_look"
                }
            ]
        },

        "shuttle_hull": {
            "text": "По всему корпусу разбросаны глубокие вмятины и длинные царапины. Некоторые повреждения выглядят так, словно шаттл врезался в плотное облако обломков на высокой скорости.",
            "choices": [
                {
                    "text": "Зайти внутрь",
                    "next": "shuttle_inside"
                },
                {
                    "text": "Продолжить осмотр обломков",
                    "next": "shuttle_debris_look"
                }
            ]
        },

        "shuttle_inside": {
            "text": "Пролетев через дыру в обшивке вы оказываетесь внутри. В невесомости медленно кружат личные вещи экипажа, вскрытые контейнеры и части внутренней отделки. Воздуха давно нет, слышен только шум вашего скафандра.",
            "choices": [
                {
                    "text": "Осмотреть вещи и груз",
                    "next": "shuttle_inside_cargo"
                },
                {
                    "text": "Отправиться в кабину",
                    "next": "shuttle_inside_cockpit"
                },
                {
                    "text": "Осмотреть жилой отсек",
                    "next": "shuttle_inside_quarters"
                },
                {
                    "text": "Выйти наружу",
                    "next": "shuttle_outside"
                }
            ]
        },

        "shuttle_inside_cargo": {
            "text": "Большинство контейнеров вскрыто ударом, но часть груза уцелела. Вы закрепляете найденные вещи лебедкой и медленно подтягиваете их к своему шаттлу.",
            "choices": [
                {
                    "text": "Вернуться к осмотру",
                    "next": "shuttle_inside"
                }
            ]
        },

        "shuttle_inside_quarters": {
            "text": "Небольшой жилой отсек перевернут вверх дном. Семейные фотографии, планшет и кружка с давно высохшими следами кофе медленно вращаются в пустоте. Создается ощущение, что экипаж покидал корабль в спешке.",
            "choices": [
                {
                    "text": "Осмотреть планшет",
                    "next": "crew_log"
                },
                {
                    "text": "Вернуться",
                    "next": "shuttle_inside"
                }
            ]
        },

        "crew_log": {
            "text": "Планшет поврежден, но последняя запись сохранилась. Экипаж сообщает о попадании в поле обломков и полной потере управления. Последняя строка обрывается на полуслове.",
            "choices": [
                {
                    "text": "Убрать планшет к себе",
                    "next": "shuttle_inside"
                }
            ]
        },

        "shuttle_inside_cockpit": {
            "text": "В кабине пилота дрейфует тело с множеством тупых ран. Лобовое стекло разбито, приборная панель полностью обесточена. В углу медленно вращается пустая бутылка виски. Аварийный передатчик продолжает автоматически повторять сообщение бедствия.",
            "choices": [
                {
                    "text": "Выключить маяк",
                    "next": "disable_beacon"
                },
                {
                    "text": "Осмотреть тело",
                    "next": "pilot_body"
                },
                {
                    "text": "Уйти из кабины",
                    "next": "shuttle_inside"
                }
            ]
        },

        "pilot_body": {
            "text": "Следов борьбы не видно. Судя по повреждениям, пилот погиб в момент столкновения. На поясе сохранился старый персональный жетон.",
            "choices": [
                {
                    "text": "Забрать жетон",
                    "next": "shuttle_inside_cockpit"
                },
                {
                    "text": "Оставить все как есть",
                    "next": "shuttle_inside_cockpit"
                }
            ]
        },

        "disable_beacon": {
            "text": "Вы отключаете аварийный маяк. Пространство вокруг окончательно погружается в тишину.",
            "choices": [
                {
                    "text": "Покинуть кабину",
                    "next": "shuttle_inside"
                }
            ]
        },

        "shuttle_outside": {
            "text": "Вы выходите через пробоину обратно в открытый космос. Свет вашего шаттла выхватывает из темноты разбросанные обломки. Космос, как обычно, молчит.",
            "choices": [
                {
                    "text": "Уйти на свой шаттл и улететь",
                    "next": "shuttle_event_end"
                },
                {
                    "text": "Вернуться обратно",
                    "next": "shuttle_inside"
                }
            ]
        },

        "shuttle_event_end": {
            "text": "Вы возвращаетесь на свой шаттл. Разбитый корабль постепенно исчезает в темноте, а аварийный сигнал остается далеко позади.",
            "choices": []
        },

        "signal_ignored": {
            "text": "Вы решаете не рисковать. Сигнал постепенно затихает, пока ваш шаттл удаляется в пустоту.",
            "choices": []
        }
    }
}

cargo_search_event = {
    "start": "entrance",
    "nodes": {
            "entrance": {
                "text": "С вами связывается шаттл СБ... -Прием, мы хотим проверить ваш шаттл на предмет контробанды",
                "choices": [
                            {
                                "text": "Согласиться",
                                "next": "search"
                            },
                            {
                                "text": "Улететь",
                                "next": "fight"
                            },
                            {
                                "text": "Дать взятку",
                                "next": "bribe"
                            }


                            ]
                        },
            "search": {
                "text": "Все чисто, благодарим за содействие",
                "choices": [
                    {
                    "text": "Продолжить путь",
                    "next": "end"
                    },
                    {
                    "text": "Развернуться и атаковать",
                    "next": "fight"
                    }

                            ]
                    },
            "fight": {
                "text": "Вы начали бой с шаттлом СБ",
                "choices": []
                    },
            "end": {
                    "text": "Вы летите дальше по своим делам",
                    "choices": []
                    },
            "bribe": {
                    "text": "Хорошо, 100 кредитов и свободен",
                    "choices": [],
                    "effect": {"money": -100}
                    }
    }
}

# ---------------- Движок ---------------- #
def event(stdscr, event):
    curses.curs_set(0)
    stdscr.clear()
    
    current = event["start"]

    h, w = stdscr.getmaxyx()

    # Размер внешнего окна
    frame_h = 15
    frame_w = 70

    start_y = (h - frame_h) // 2
    start_x = (w - frame_w) // 2

    # Внешнее окно с рамкой
    frame = curses.newwin(frame_h, frame_w, start_y, start_x)

    # Внутреннее окно для содержимого
    win = frame.derwin(frame_h - 2, frame_w - 2, 1, 1)
    win.keypad(True)

    while True:

        node = event["nodes"][current]
        if "effect" in node:
            player.money += node["effect"]["money"]

        if not node["choices"]:
            frame.clear()
            frame.box()

            win.clear()
            win.addstr(1, 0, node["text"])
            win.addstr(frame_h - 5, 0, "Нажмите любую клавишу...")

            frame.refresh()
            win.refresh()
            win.getch()
            break

        selected = 0

        while True:

            frame.clear()
            frame.box()
            win.clear()

            # Разделитель
            win.addstr(0, 0, "=" * (frame_w - 4))

            # Текст события
            win.addstr(2, 0, node["text"])

            # Варианты
            y = 6
            for i, choice in enumerate(node["choices"]):
                if i == selected:
                    win.attron(curses.A_REVERSE)
                win.addstr(y + i, 2, choice["text"])
                if i == selected:
                    win.attroff(curses.A_REVERSE)

            frame.refresh()
            win.refresh()

            key = win.getch()

            if key == curses.KEY_UP:
                selected = (selected - 1) % len(node["choices"])

            elif key == curses.KEY_DOWN:
                selected = (selected + 1) % len(node["choices"])

            elif key in (10, 13, curses.KEY_ENTER):
                current = node["choices"][selected]["next"]
                break
