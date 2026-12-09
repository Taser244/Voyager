from collections import Counter

starting_shuttles = {
	"Gryphon L-C": {
		"storage_size": 20,
		"storage": {},
		"weapons": ["small_laser"],
		"engines": 2,
		"speed": 4,
		"ship_size": 8,
		"specialty": "all_purpose",
		"extra_crew": 1,
		"hull_durability": 30,
		"shield_durability": 15,
		"equipment_slots": 2,
		"fuel_cap": 50,
		"fuel_consumption": 10,
		"price": "75000",
		"desc": "Небольшой гражданский шаттл. Быстрый, с небольшим складом и одной лазерной пушкой.",
		"desc_extended": "Гражданская модификация военного ударного шаттла Gryphon Light, оружейные системы заменены небольшим складом и личной каютой, оставив лишь одну легкую лазерную пушку. Пользуется большим спросом среди начинающих пилотов за низкую цену и комфортный интерьер."
		},
	
	"Mule-D30": {
		"storage_size": 60,
		"storage": {},
		"weapons": ["none"],
		"engines": 1,
		"speed": 2,
		"ship_size": 14,
		"specialty": "cargo",
		"extra_crew": 4,
		"hull_durability": 50,
		"shield_durability": 0,
		"equipment_slots": 3,
		"fuel_cap": 100,
		"fuel_consumption": 12,
		"price": "60000",
		"desc": "Рабочий грузовой шаттл. Без вооружения, но с крупных хранилищем и койками экипажа.",
		"desc_extended": "Стандартный грузовой шаттл большинства небольших компаний. Все свободное место пожертвовано ради складов, включая вооружение и удобные каюты. Способен нести небольшой экипаж."
		},
	
	"Eagle-AG": {
		"storage_size": 10,
		"storage": {},
		"weapons": ["30mm_autocannon", "30mm_autocannon"],
		"engines": 2,
		"speed": 5,
		"ship_size": 6,
		"specialty": "assault",
		"extra_crew": 0,
		"hull_durability": 15,
		"shield_durability": 40,
		"equipment_slots": 1,
		"fuel_cap": 40,
		"fuel_consumption": 5,
		"price": "85000",
		"desc": "Устаревший штурмовик. Высокая боевая мощь и прочные щиты взамен всему остальному.",
		"desc_extended": "Списанный штурмовой разведчик, созданный для охраны флангов и разведки в авангарде. Активно использовался в период 'Диких рукавов' и корпоративных войн несколько десятилетий назад."
		},

	"Observer-D": {
		"storage_size": 25,
		"storage": {},
		"weapons": ["50cal_machinegun"],
		"engines": 1,
		"speed": 2,
		"ship_size": 10,
		"specialty": "science",
		"extra_crew": 2,
		"hull_durability": 25,
		"shield_durability": 10,
		"equipment_slots": 4,
		"fuel_cap": 50,
		"fuel_consumption": 8,
		"price": "80000",
		"desc": "Небольшая полевая исследовательская станция. Несет базовый минимум для изучения.",
		"desc_extended": "Самая малая исследовательская станция серии Observer, оборудованная пулеметом и минимальным набором инструментов для сбора данных и изучения космоса. Не самая надежная в своем классе, прочем как и вся серия Observer."
		}
}

weapons_db = {
    "30mm_autocannon": {
        "name": "Автоматическая штурмовая пушка 30мм",
        "type": "kinetic",
        "damage": 3,
        "fire_rate": 5,
        "ammo_cap": 50
    },
    "small_laser": {
        "name": "Малая лазерная пушка",
        "type": "energy",
		"damage": 10,
		"fire_rate": 1,
		"ammo_cap": None,
    },
    "none":{
    	'name': "Вооружение отсутствует"
    },
    "50cal_machinegun": {
    	"name": "Тяжелый пулемет .50 калибра",
    	"type": "kinetic",
    	"damage": 1,
    	"fire_rate": 5,
    	"ammo_cap": 100
    }
}
