import random
import character_data
import weapons_database

human_male_names = [
    "Мухаммед", "Александр", "Михаил", "Давид", "Даниил",
    "Иван", "Али", "Ахмед", "Омар", "Юсуф",
    "Вэй", "Лукас", "Матео", "Ной", "Лиам",
    "Сантьяго", "Хироси", "Радж", "Арджун", "Этан",
    "Лео", "Карлос", "Дмитрий", "Артём", "Максим", "Рэпер"
]

human_female_names = [
    "Мария", "Анна", "София", "Эмма", "Оливия",
    "Аиша", "Фатима", "Марьям", "Сара", "Хана",
    "Вэй", "Мэй", "Майя", "Изабелла", "Амелия",
    "Миа", "Ава", "Зои", "Юки", "Прия",
    "Ананья", "Лейла", "Нур", "Камила", "Елена",
]

human_male_surnames = [
    "Иванов", "Смирнов", "Кузнецов", "Попов", "Васильев",
    "Петров", "Соколов", "Михайлов", "Новиков", "Фёдоров",
    "Морозов", "Волков", "Алиев", "Ахмедов", "Мухаммедов",
    "Ким", "Ли", "Ван", "Чжан", "Чен",
    "Гарсия", "Мартинес", "Родригес", "Сильва", "Кумар", "Шаман"
]

human_female_surnames = [
    "Иванова", "Смирнова", "Кузнецова", "Попова", "Васильева",
    "Петрова", "Соколова", "Михайлова", "Новикова", "Фёдорова",
    "Морозова", "Волкова", "Алиева", "Ахмедова", "Мухаммедова",
    "Ким", "Ли", "Ван", "Чжан", "Чен",
    "Гарсия", "Мартинес", "Родригес", "Сильва", "Кумар",
]

slimeperson_male_names = ['Бу', "Лу", "Гу", "Плюм", "Буль", "Пульп", "Хлюп"]
slimeperson_female_names = slimeperson_male_names
slimeperson_male_surnames = ["Бульк", "Пульский", "Хлюп", "Слимов"]
slimeperson_female_surnames = ["Бульк", "Пульская", "Хлюп", "Слимова", "Ливская"]

dwarf_male_names = ["Бофур", "Ори", "Дайн", "Траин",
    "Трор", "Дурин", "Фундин", "Фрерин", "Фарин", "Наин", "Борин", "Фрор",
    "Бруэнор", "Флинт", "Харбэк", "Мурадин", "Магни", "Бранн", "Курдран",
    "Фалстад", "Готрек", "Унгрим", "Торгрим", "Белегар", "Казадор",
    "Громбриндал", "Альрик", "Снорри", "Дуэйн", "Варрик", "Огрен",
    "Бхелен", "Триан", "Горим", "Коган", "Орсик", "Килдрек", "Тордек",
    "Моргран", "Рурик", "Даррак", "Гардейн", "Таклинн", "Ульфгар",
    "Вондал", "Брокк", "Эйтри", "Синдри", "Андвари", "Регин", "Альберих",
    "Кхалгар", "Торек", "Грунд", "Дорник", "Крагнор", "Вальгрим",
    "Хродгар", "Стальгрим"
]
dwarf_female_names = [
    "Дис", "Амбер", "Артин", "Аудхильд", "Бардрин", "Дагнал", "Дайса",
    "Эльдет", "Фалкрунн", "Финеллен", "Гуннлода", "Гурдис", "Хелья",
    "Хлин", "Катра", "Кристрид", "Ильда", "Лифраса", "Мардред", "Рисвинн",
    "Саннл", "Торбера", "Торгга", "Вистра", "Бранка", "Дагна", "Рика",
    "Зерлинда", "Хеспит", "Сигрун", "Мойра", "Франка", "Калхи", "Надежда",
    "Друска", "Хельна", "Кона", "Бринья", "Сигрид", "Фрейда", "Гудрун",
    "Ингрид", "Астрид", "Торунн", "Сванхильд", "Рагна", "Хильда",
    "Бригитта", "Эйдис", "Грета", "Карина", "Мод", "Тора", "Ингеборг",
    "Сольвейг"
]
dwarf_male_surnames = ["Стальная Гора", "Кровавобородый", "Черный Камень", "Белый Камень", "Мудрый Ус", "Зеленый Холм"]
dwarf_female_surnames = dwarf_male_surnames

operative_name = ["Оперативник"]
callsigns = [
    "Alfa", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot", "Golf", "Hotel",
    "India", "Juliett", "Kilo", "Lima", "Mike", "November", "Oscar", "Papa",
    "Quebec", "Romeo", "Sierra", "Tango", "Uniform", "Victor", "Whiskey",
    "X-ray", "Yankee", "Zulu",

    "Viper", "Ghost", "Reaper", "Phantom", "Spectre", "Raven", "Hawk",
    "Falcon", "Wolf", "Cobra", "Python", "Raptor", "Wraith", "Stalker",
    "Hunter", "Nomad", "Vortex", "Shadow", "Predator", "Titan",

    "Blackout", "Overlord", "Nightfall", "Deadlock", "Crossfire", "Warlock",
    "Sentinel", "Outlaw", "Havoc", "Rogue", "Onyx", "Vandal", "Zero",
    "Ranger", "Striker", "Blizzard", "Scorpion", "Nightmare", "Kraken",
    "Tempest",

    "Alpha-One", "Bravo-Six", "Ghost-One", "Zero-Dark", "Black-Fox",
    "Red-Wolf", "Silent-Three", "Omega", "Sigma", "Epsilon", "Delta-Zero",
    "Echo-Seven", "Shadow-Two", "Phantom-Six", "Viper-One",

    "Blackthorn", "Ironclad", "Silverback", "Darkstar", "Bloodhound",
    "Nightshade", "Stormbreaker", "Hellhound", "Firestorm", "Coldsteel",
    "Grimlock", "Steelwolf", "Redhawk", "Frostbite", "Dreadnought"
]

first_name_database = {
	"Человек": {"male": human_male_names, "female": human_female_names},
	"Слаймолюд": {"male": slimeperson_male_names, "female": slimeperson_female_names},
	"Дворф": {"male": dwarf_male_names, "female": dwarf_female_names}
}

second_name_database = {
	"Человек": {"male": human_male_surnames, "female": human_female_surnames},
	"Слаймолюд": {"male": slimeperson_male_surnames, "female": slimeperson_female_surnames},
	"Дворф": {"male": dwarf_male_surnames, "female": dwarf_female_surnames}
}

def get_height(race, gender):
	race_height_data = {
		"Человек": {
		"male": {"min_height": 155, "max_height": 190},
		"female": {"min_height": 145, "max_height": 180} 
			},
		"Слаймолюд": {
		"male": {"min_height": 145, "max_height": 170},
		"female": {"min_height": 135, "max_height": 160} 
			},
		"Дворф": {
		"male": {"min_height": 110, "max_height": 140},
		"female": {"min_height": 100, "max_height": 140} 
			},
		"Дизор": {
		"male": {"min_height": 200, "max_height": 240},
		"female": {"min_height": 190, "max_height": 230} 
			},
		"Афинт": {
		"male": {"min_height": 135, "max_height": 160},
		"female": {"min_height": 125, "max_height": 160} 
			},
		"Нахлант": {
		"male": {"min_height": 150, "max_height": 170},
		"female": {"min_height": 210, "max_height": 260} 
			},
		"Квалл": {
		"male": {"min_height": 120, "max_height": 150},
		"female": {"min_height": 110, "max_height": 140} 
			}
	}
	return random.randint(race_height_data[race][gender]["min_height"], race_height_data[race][gender]["max_height"])

age_data = {
	"Человек": {"min_age": 18, "max_age": 75},
	"Слаймолюд": {"min_age": 20, "max_age": 100},
	"Дворф": {"min_age": 50, "max_age": 320},
}

def get_age(race):
	return random.randint(age_data[race]["min_age"], age_data[race]["max_age"])

personalities = [
    "спокойный",
    "агрессивный",
    "весёлый",
    "мрачный",
    "умный",
    "глупый",
    "смелый",
    "трусливый",
    "честный",
    "коварный",
    "дружелюбный",
    "замкнутый",
    "заботливый",
    "эгоистичный",
    "уверенный",
    "амбициозный",
    "упрямый",
    "рациональный",
]

def create_npc(tag):
	if tag == None:
		pass
	npc = {}
	npc["race"] = random.choice(list(character_data.races.keys()))
	npc["gender"] = random.choice(["male", "female"])
	npc["name"] = str(random.choice(first_name_database[npc["race"]][npc["gender"]])) + " " + str(random.choice(second_name_database[npc["race"]][npc["gender"]]))
	npc["height"] = get_height(npc["race"], npc["gender"])
	npc["age"] = get_age(npc["race"])
	npc["personality"] = random.choice(personalities)
	npc["job"] = random.choice(list(character_data.life_paths.keys()))
	#npc["likes"]
	#npc["dislikes"]

	if tag == "oper":
		npc["name"] = f"{random.choice(operative_name)} {random.choice(callsigns)}"


	return npc


def create_enemy(tag):
	enemy = {}
	enemy["race"] = random.choice(list(character_data.races.keys()))
	enemy["gender"] = random.choice(["male", "female"])
	enemy["name"] = f"{random.choice(operative_name)} {random.choice(callsigns)}"
	enemy["weapon"] = random.choice(list(weapons_database.weapons_data))
	enemy["weapon"] = {'name': enemy["weapon"]} | weapons_database.weapons_data[enemy["weapon"]] | weapons_database.caliber_data[weapons_database.weapons_data[enemy["weapon"]]["caliber"]]
	enemy["armor"] = {
		"helmet": random.choice(list(weapons_database.armor_helmets.items())),
		"vest": random.choice(list(weapons_database.armor_bodyarmor.items())),
	}
	return enemy

def get_npc(tag=None):
	while True:
		try:
			npc = create_npc(tag)
			break
		except Exception as e:
			continue
	return npc

def get_enemy(tag=None):
	enemy = create_enemy(tag)
	return enemy

#npc = get_enemy()
#print(npc)
#print(f"Перед вами {npc["race"]} ростом {npc["height"]} см в возрасте {npc["age"]} лет, которого зовут {npc["name"]}, чей характер {npc["personality"]}")
#print(f"Должность: {npc['job']}")	