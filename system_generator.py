import random
import hashlib
import galaxy_generator as gen
import name_gen
import os
import json
import dynamic_shuttle_system as shuttles
system_saves = {}

star_types = [
    "Красный карлик",
    "Оранжевый карлик",
    "Желтый карлик",
    "Голубая звезда",
    "Красный гигант",
    "Голубой гигант",
    "Красный сверхгигант",
    "Голубой сверхгигант",
    "Белый карлик",
    "Коричневый карлик",
    "Субкарлик",
    "Субгигант",
    "Звезда Вольфа-Райе",
    "Переменная звезда",
    "Нейтронная звезда",
    "Магнетар",
    "Пульсар",
    "Протозвезда",
    "Гипергигант"
]

space_nations = [
    "Корпорация Dominium",
    "Союз Союзных Звезд",
    "Синдикат",
    "Объединенное Королевство",
    "Транс-Звездная Республика",
    "Совет Секторов",
    "Фронтир",
    "Протекторат 'Вега'",
    "Сектор Мертвой Руки"
]

def name_to_seed(name: str) -> int:
	h = hashlib.sha256(name.encode()).hexdigest()
	return int(h[:16], 16)


system_info = {
	"СИСТЕМА": None,
	"ЗВЕЗДА": None,
	"НАСЕЛЕНИЕ": None,
	"КОНТРОЛЬ": None,
	"ТРАНСЛЯЦИЯ": None,
    "ОБЪЕКТЫ": None
}

# 1 - Ужасно
# 2 - Плохо
# 3 - Посредственно
# 4 - Хорошо
# 5 - Отлично

secret_system_info = {
    'Экономическое состояние': None,
    'Экономическая тенденция': None,
    'Безопасность': None,
    'Честность власти': None,
    'Военная сила': None,
    'Противодействие ОПГ': None
}

#print(random.choice(names))

def modify(secret_system_info, stat, delta):
    return max(1, min(5, secret_system_info[stat] + delta))

def system_gen(seed):
    for i in secret_system_info:
        secret_system_info[i] = seed.randint(1, 5)
    if secret_system_info["Экономическое состояние"] >= 4:
        modify(secret_system_info, "Экономическая тенденция", +1)
    else:
        modify(secret_system_info, "Экономическая тенденция", -1)
    if secret_system_info["Военная сила"] >= 3:
        modify(secret_system_info, "Безопасность", +1)
        modify(secret_system_info, "Противодействие ОПГ", +1)
    else:
        modify(secret_system_info, "Безопасность", -1)
        modify(secret_system_info, "Противодействие ОПГ", -1)
    if secret_system_info["Честность власти"] >= 3:
        modify(secret_system_info, "Экономическое состояние", +1)
        modify(secret_system_info, "Противодействие ОПГ", +1)
    else:
        modify(secret_system_info, "Экономическое состояние", -1)
        modify(secret_system_info, "Противодействие ОПГ", -1)
    if secret_system_info["Противодействие ОПГ"] >= 3:
        modify(secret_system_info, "Безопасность", +1)
        modify(secret_system_info, "Экономическая тенденция", +1)
    else:
        modify(secret_system_info, "Безопасность", -1)
        modify(secret_system_info, "Экономическая тенденция", -1)

    #Название
    system_info["СИСТЕМА"] = gen.current
    #ЗВЕЗДА
    system_info["ЗВЕЗДА"] = seed.choice(star_types)
    #НАСЕЛЕНИЕ
    system_info["НАСЕЛЕНИЕ"] = round(seed.randint(5000, 70000), 1)
    #КОНТРОЛЬ
    system_info["КОНТРОЛЬ"] = seed.choice(space_nations)
    #ОБЪЕКТЫЫ
    system_info["ОБЪЕКТЫ"] = poi_gen(seed)

    system_info["active_shuttles"] = {}
    for i in range(6):
        system_info["active_shuttles"][i] = shuttles.create_shuttle(system_info["ОБЪЕКТЫ"])
    
pois = {
    "Космическая станция": 10,
    "Сортировочный узел": 1,
    "Космический паб": 2,
    "Шахтерский аванпост": 3,
    "Военная база": 1,
    "Научный полигон": 2,
    "Маяк связи": 1,
    "Космоврата": 1,
    "Лунная база": 2,
    "Обсерватория": 1
}


def poi_gen(seed):
    number_of_poi = seed.randint(3, 8)
    if number_of_poi > sum(pois.values()):
        raise ValueError("Слишком много")
    pool = []
    for obj, max_count in pois.items():
        pool.extend([obj] * max_count)
    result = seed.sample(pool, number_of_poi)
    for i in range(len(result)):
        index = name_gen.generate_unique_name()
        result[i] = result[i] + " " + index
    return result


def generate_system(name):
    seed = random.Random(name_to_seed(name))
    system_gen(seed)
    overall_system = system_info | secret_system_info

    if name in system_saves:
        system_info["ОБЪЕКТЫ"] = system_saves[name]["ОБЪЕКТЫ"]

    # сохранение
    if name not in system_saves:
        system_saves[name] = overall_system
        folder = "systems"
        filename = os.path.join(folder, "system_saves" + ".json")
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(system_saves, file, ensure_ascii=False, indent=4)
    return overall_system