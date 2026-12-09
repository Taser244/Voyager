import random
import system_generator as sys_gen
import economy

# КОДЫ - Зеленый, Синий, Красный, Гамма, Дельта. По возрастанию

station_codes = {
	"Зеленый": 50,
	"Синий": 10,
	"Красный": 15,
	"Гамма": 2,
	"Дельта": 1
}

station_types = {
    # Частые
    'Торговая': 20, # Стандартная станция
    'Промышленная': 15, # металлы, инструменты  и прочее
    'Добывающая': 15, # руды, ископаемые
    #'Ремонтная': 15, # запчасти,

    # Необычные
    'Логистическая': 12, # Фактически торговая+, больше приколов 
    #'Научная': 10, # технологии и импланты
    #'Военная': 10, # Оружие, снаряжение

    # Редкие
    #'Курортная': 5, # че нибудь придумаю
    #'Паломническая': 5, # гарант храм и культ
    #'Корпоративная штаб-квартира': 5, # гарант штаб кваритра рандом корпы

    # Очень редкие
    #'Дипломатическая': 1, # гарант посольства стран
    #'Столичная': 1, # Универсальная мега-станция, даже малый размер имеет кучу всего
}

station_classes = {
	'Малая': 1,
	'Средняя': 3.2,
	'Крупная': 10.2,
	'Центральная': 25.0
}

standart_departments = [
    "Верфь",
    "Мостик",
    "Бриг СБ",
    "Медотсек",
    "Инженерный отдел",
    "Бар",
    "Технические тоннели",
    "Торговый терминал",
]

smallStation_departments = standart_departments.copy()
mediumStation_departments = standart_departments + ["Храм", "Научный отдел"]
largeStation_departments = mediumStation_departments + ["Биржа", "Жилой отсек", "Юридический отдел"]
centralStation_departments = largeStation_departments + ['Дипломатический район']

station_departments = {
	"Малая": smallStation_departments,
	"Средняя": mediumStation_departments,
	"Крупная": largeStation_departments,
	"Центральная": centralStation_departments
}

trade_volumes = {
	"Нишевый рынок": 1,
	"Обычный рынок": 2,
	"Бурный рынок": 3
}

docks_volumes = {
	"Пустуют": 1,
	"Малая плостность": 2,
	"Обычный день": 3,
	"Высокая нагрузка": 4
}

blackmarket_volumes = {
	"Отсутствует": 1,
	"В тени": 2,
	"Ведет дела": 3,
	"Открытая торговля": 4,
	"Черная станция": 5
}

station_info = {
# Основные параметры
	'name': None,
	'current_code': None,
	'population': None,
	'station_class': None, #Малая, Средняя, Крупная, Центральная
	'station_type': None, #типы станции описать позже
#Экономика
	'trade_volume': None, #Нишевый рынок, обычный рынок, бурный рынок
	'docks': None, #Заполненность доков, пустуют, малая плотность, обычный день, высокая нагрузка, почти полон
#Закон
	'crime_level': None, #Зависит от уровня сектора в целом
	'corruption': None, #Тоже зависит от уровня сектора
#Стостояние
	'condition': None, #В упадке, поврежденная, грязная, чистая, целая, новая
#Криминал
	'black_market_activity': None, #Залег на дно, держится в тени, торгует, открытые дела, черная станция
# Модули и отделы
	'departments': [], #базовые, опередлять от station_class
	'special': [], #особые, количество определять от station_class, типы определять отдельно
	'economy': {}, #сюда записывается состояние экономики из economy.py ПОКА НЕ РЕАЛИЗОВАННО
	'economy_life': {},
	'economy_shipments': []

}


def station_gen(current_system, current_poi):
	#ОСНОВНЫЕ ПАРАМЕТРЫ
	station_info["name"] = current_poi
	station_info["current_code"] = random.choices(list(station_codes.keys()), weights=station_codes.values(), k=1)
	station_info["population"] = current_system["НАСЕЛЕНИЕ"] // 2
	station_info["station_class"] = random.choices(list(station_classes.keys()))
	station_info["station_type"] = random.choices(list(station_types.keys()), weights=station_types.values(), k=1)
	station_info["population"] = int(random.randint(9000, 15000) * station_classes[station_info["station_class"][0]])

	# ЭКОНОМИКА
	station_info["trade_volume"] = random.choices(list(trade_volumes.keys()))
	station_info["docks"] = random.choices(list(docks_volumes.keys()))

	# ЗАКОН

	# Состояние

	# Криминал
	station_info["black_market_activity"] = random.choices(list(blackmarket_volumes.keys()))

	# Отделы
	station_info["departments"] = station_departments[station_info["station_class"][0]]
	economics, economics_life = economy.generate_items(station_info)
	station_info["economy"] = economics
	station_info["economy_life"] = economics_life
	return station_info

