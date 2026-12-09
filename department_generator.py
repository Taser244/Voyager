import random
import space_station_gen as station_gen

selected_department = "Бар"

def docks():
    pass
def command():
    pass
def sec():
    pass
def medbay():
    pass
def engineer():
    pass
def bar():
    station_personnel = [
        "Инженер",
        "Пилот шаттла",
        "Навигатор",
        "Врач",
        "Хирург",
        "Парамедик",
        "Психолог",
        "Учёный",
        "Биолог",
        "Химик",
        "Физик",
        "Системный администратор",
        "Специалист по связи",
        "Офицер безопасности",
        "Детектив службы безопасности",
        "Глава Службы Безопасности",
        "Капитан станции",
        "Глава Персонала",
        "Старший инженер",
        "Квартирмейстер",
        "Научный руководитель",
        "Главный врач",
        "Бухгалтер",
        "Агент внутренних дел",
        "Повар",
        "Бармен",
        "Уборщик",
        "Грузчик",
        "Клоун",
        "Мим",
        "Представитель ЦК",
        "Турист",
        "Репортер",
        "Подозрительная личность",
        "Неизвестный в маске",
    ]
    acts = ["Заказать...", "Спросить о слухах", "Поговорить...", "Назад"]
    visitors = random.sample(station_personnel, random.randint(3, 7))
    return visitors, acts

def maints():
    pass
def cargo():
    pass
def church():
    pass
def rnd():
    pass
def stocks():
    pass
def quarters():
    pass
def legal():
    pass
def diplomatic():
    pass

departments = {
    'Верфь':docks,
    'Мостик': command,
    'Отдел СБ': sec,
    'Медотсек': medbay,
    'Инженерный отдел': engineer, 
    'Бар': bar, 
    'Технические тоннели': maints, 
    'Отдел Снабжения':cargo, 
    'Храм': church, 
    'Научный отдел': rnd, 
    'Биржа': stocks, 
    'Жилой отсек': quarters, 
    'Юридический отдел': legal, 
    'Дипломатический район': diplomatic
}


def general(selected_department):
    if selected_department in departments:
        return departments[selected_department]()

