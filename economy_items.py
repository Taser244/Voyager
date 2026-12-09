#они должны быть везде

base_items = ["Пища",
            "Вода",
            "Медикаменты"
            ]

# наука

science_items = ["Электроника",
                "Данные",
                "Научное оборудование",
                "Артефакты"
                ]
# добыча

mining_items = ["Железная руда",
                "Медная руда",
                "Алюминиевая руда",
                "Свинцовая руда",
                "Цинковая руда",
                "Никелевая руда",
                "Кобальтовая руда",
                "Марганцевая руда",
                "Хромовая руда",
                "Оловянная руда",
                "Титановая руда",
                "Молибденовая руда",
                ]

rare_mining_items = [
                "Золотая руда",
                "Серебряная руда",
                "Платиновая руда",
                "Палладиевая руда",
                "Иридиевая руда",
                "Осмиевая руда",
                "Родиевая руда",
                "Рутениевая руда",
                ]

exotic_mining_items = [
                    "Урановая руда",
                    "Ториевая руда",
                    "Литиевая руда",
                    "Бериллиевая руда",
                    "Вольфрамовая руда",
                    "Ниобиевая руда",
                    "Танталовая руда",
                    "Ванадиевая руда",
                    ]

#обработка руд

smelting_items = [
                "Железо",
                "Медь",
                "Алюминий",
                "Свинец",
                "Цинк",
                "Никель",
                "Кобальт",
                "Марганец",
                "Хром",
                "Олово",
                "Титан",
                "Молибден",
                ]

rare_smelting_items = [
                    "Золото",
                    "Серебро",
                    "Платина",
                    "Палладий",
                    "Иридий",
                    "Осмий",
                    "Родий",
                    "Рутений",
                    ]
exotic_smelting_items = [
                    "Уран",
                    "Торий",
                    "Литий",
                    "Бериллий",
                    "Вольфрам",
                    "Ниобий",
                    "Тантал",
                    "Ванадий",
                    ]


item_stats = {
    "Пища": {"price": 12, "base_price": 12, "demand": 0.72, "life": 12, "amount": 90, "max_amount": 400},
    "Вода": {"price": 8, "base_price": 8, "demand": 0.78, "life": 20, "amount": 110, "max_amount": 500},
    "Медикаменты": {"price": 60, "base_price": 60, "demand": 0.48, "life": 80, "amount": 30, "max_amount": 180},
    "Топливо": {"price": 45, "base_price": 45, "demand": 0.62, "life": 999, "amount": 65, "max_amount": 300},

    # Обычные руды
    "Железная руда": {"price": 18, "base_price": 18, "demand": 0.70, "life": 9999, "amount": 150, "max_amount": 450},
    "Медная руда": {"price": 25, "base_price": 25, "demand": 0.68, "life": 9999, "amount": 130, "max_amount": 350},
    "Алюминиевая руда": {"price": 22, "base_price": 22, "demand": 0.64, "life": 9999, "amount": 120, "max_amount": 320},
    "Свинцовая руда": {"price": 28, "base_price": 28, "demand": 0.48, "life": 9999, "amount": 90, "max_amount": 240},
    "Цинковая руда": {"price": 30, "base_price": 30, "demand": 0.52, "life": 9999, "amount": 85, "max_amount": 220},
    "Никелевая руда": {"price": 42, "base_price": 42, "demand": 0.56, "life": 9999, "amount": 65, "max_amount": 170},
    "Кобальтовая руда": {"price": 68, "base_price": 68, "demand": 0.46, "life": 9999, "amount": 40, "max_amount": 110},
    "Марганцевая руда": {"price": 34, "base_price": 34, "demand": 0.44, "life": 9999, "amount": 60, "max_amount": 160},
    "Хромовая руда": {"price": 48, "base_price": 48, "demand": 0.43, "life": 9999, "amount": 50, "max_amount": 140},
    "Оловянная руда": {"price": 52, "base_price": 52, "demand": 0.39, "life": 9999, "amount": 45, "max_amount": 120},
    "Титановая руда": {"price": 82, "base_price": 82, "demand": 0.45, "life": 9999, "amount": 35, "max_amount": 100},
    "Молибденовая руда": {"price": 74, "base_price": 74, "demand": 0.38, "life": 9999, "amount": 30, "max_amount": 90},

    # Драгоценные руды
    "Золотая руда": {"price": 240, "base_price": 240, "demand": 0.32, "life": 9999, "amount": 18, "max_amount": 45},
    "Серебряная руда": {"price": 130, "base_price": 130, "demand": 0.42, "life": 9999, "amount": 25, "max_amount": 65},
    "Платиновая руда": {"price": 420, "base_price": 420, "demand": 0.29, "life": 9999, "amount": 10, "max_amount": 30},
    "Палладиевая руда": {"price": 520, "base_price": 520, "demand": 0.31, "life": 9999, "amount": 8, "max_amount": 25},
    "Иридиевая руда": {"price": 900, "base_price": 900, "demand": 0.18, "life": 9999, "amount": 4, "max_amount": 12},
    "Осмиевая руда": {"price": 980, "base_price": 980, "demand": 0.14, "life": 9999, "amount": 3, "max_amount": 10},
    "Родиевая руда": {"price": 1500, "base_price": 1500, "demand": 0.22, "life": 9999, "amount": 2, "max_amount": 7},
    "Рутениевая руда": {"price": 620, "base_price": 620, "demand": 0.24, "life": 9999, "amount": 5, "max_amount": 15},

    # Экзотические руды
    "Урановая руда": {"price": 220, "base_price": 220, "demand": 0.28, "life": 9999, "amount": 10, "max_amount": 30},
    "Ториевая руда": {"price": 260, "base_price": 260, "demand": 0.19, "life": 9999, "amount": 7, "max_amount": 22},
    "Литиевая руда": {"price": 120, "base_price": 120, "demand": 0.58, "life": 9999, "amount": 35, "max_amount": 100},
    "Бериллиевая руда": {"price": 180, "base_price": 180, "demand": 0.34, "life": 9999, "amount": 15, "max_amount": 45},
    "Вольфрамовая руда": {"price": 170, "base_price": 170, "demand": 0.42, "life": 9999, "amount": 20, "max_amount": 55},
    "Ниобиевая руда": {"price": 240, "base_price": 240, "demand": 0.30, "life": 9999, "amount": 12, "max_amount": 35},
    "Танталовая руда": {"price": 360, "base_price": 360, "demand": 0.27, "life": 9999, "amount": 7, "max_amount": 20},
    "Ванадиевая руда": {"price": 140, "base_price": 140, "demand": 0.40, "life": 9999, "amount": 25, "max_amount": 70},

    # Обычные металлы
    "Железо": {"price": 34, "base_price": 34, "demand": 0.82, "life": 9999, "amount": 120, "max_amount": 350},
    "Медь": {"price": 48, "base_price": 48, "demand": 0.79, "life": 9999, "amount": 105, "max_amount": 300},
    "Алюминий": {"price": 42, "base_price": 42, "demand": 0.76, "life": 9999, "amount": 100, "max_amount": 280},
    "Свинец": {"price": 56, "base_price": 56, "demand": 0.55, "life": 9999, "amount": 75, "max_amount": 200},
    "Цинк": {"price": 60, "base_price": 60, "demand": 0.59, "life": 9999, "amount": 70, "max_amount": 190},
    "Никель": {"price": 90, "base_price": 90, "demand": 0.65, "life": 9999, "amount": 55, "max_amount": 150},
    "Кобальт": {"price": 150, "base_price": 150, "demand": 0.61, "life": 9999, "amount": 35, "max_amount": 90},
    "Марганец": {"price": 68, "base_price": 68, "demand": 0.51, "life": 9999, "amount": 60, "max_amount": 160},
    "Хром": {"price": 100, "base_price": 100, "demand": 0.54, "life": 9999, "amount": 45, "max_amount": 120},
    "Олово": {"price": 110, "base_price": 110, "demand": 0.50, "life": 9999, "amount": 38, "max_amount": 100},
    "Титан": {"price": 185, "base_price": 185, "demand": 0.57, "life": 9999, "amount": 28, "max_amount": 75},
    "Молибден": {"price": 165, "base_price": 165, "demand": 0.48, "life": 9999, "amount": 25, "max_amount": 70},

    # Драгоценные металлы
    "Золото": {"price": 380, "base_price": 380, "demand": 0.46, "life": 9999, "amount": 12, "max_amount": 35},
    "Серебро": {"price": 210, "base_price": 210, "demand": 0.52, "life": 9999, "amount": 18, "max_amount": 55},
    "Платина": {"price": 650, "base_price": 650, "demand": 0.36, "life": 9999, "amount": 7, "max_amount": 22},
    "Палладий": {"price": 820, "base_price": 820, "demand": 0.38, "life": 9999, "amount": 5, "max_amount": 18},
    "Иридий": {"price": 1350, "base_price": 1350, "demand": 0.21, "life": 9999, "amount": 2, "max_amount": 8},
    "Осмий": {"price": 1450, "base_price": 1450, "demand": 0.15, "life": 9999, "amount": 1, "max_amount": 6},
    "Родий": {"price": 2200, "base_price": 2200, "demand": 0.25, "life": 9999, "amount": 1, "max_amount": 4},
    "Рутений": {"price": 980, "base_price": 980, "demand": 0.29, "life": 9999, "amount": 3, "max_amount": 10},

    # Экзотические металлы
    "Уран": {"price": 480, "base_price": 480, "demand": 0.30, "life": 9999, "amount": 6, "max_amount": 18},
    "Торий": {"price": 560, "base_price": 560, "demand": 0.22, "life": 9999, "amount": 5, "max_amount": 14},
    "Литий": {"price": 250, "base_price": 250, "demand": 0.68, "life": 9999, "amount": 20, "max_amount": 60},
    "Бериллий": {"price": 420, "base_price": 420, "demand": 0.39, "life": 9999, "amount": 10, "max_amount": 28},
    "Вольфрам": {"price": 360, "base_price": 360, "demand": 0.51, "life": 9999, "amount": 13, "max_amount": 38},
    "Ниобий": {"price": 520, "base_price": 520, "demand": 0.35, "life": 9999, "amount": 8, "max_amount": 24},
    "Тантал": {"price": 760, "base_price": 760, "demand": 0.32, "life": 9999, "amount": 5, "max_amount": 14},
    "Ванадий": {"price": 290, "base_price": 290, "demand": 0.47, "life": 9999, "amount": 16, "max_amount": 45},
}
