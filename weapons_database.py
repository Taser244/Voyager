#reload_rate это полная перезарядка
#barrel_lenght в дюимах (inch)
#muzzle_velocity в метрах в секунду mps
#muzzle_energy в джоулях
#weight в килограммах
#length в дюимах

"""
tiers:
1 - устаревшее оружие
2 - гражданское
3 - корпоративное
4 - военное
5 - легендарное (единственный/малочисленный образец, уникальная модификация и так далее)

"""

weapons_data_revolvers = {
    "Rover Python": {
        "caliber": ".357 Magnum FMJ",
        "ammo_cap": 6,
        "max_ammo": 6,
        "rpm": 350,
        "reload_rate": 8,
        "barrel_length": 4,
        "muzzle_velocity": 380,
        "weight": 1.191,
        "length": 9.75,
        "tags": {
            "double_action": True,
            "cylinder_release": True,
        },
        "tier": 2
    }
}

weapons_data_pistols = {
    "Ruger Standard": {
        "caliber": ".22 LNR",
        "ammo_cap": 10,
        "max_ammo": 10,
        "rpm": 600,
        "reload_rate": 2,
        "barrel_length": 4.75,
        "muzzle_velocity": 330,
        "weight": 0.8,
        "length": 9,
        "tags": {
            "semi_auto_fire": True,
            "chamber": True,
            "slide_stop": True,
            "full_reload_only": True,
        },
        "tier": 2
    }
}

weapons_data_rifles = {
    "AR-20": {
        "caliber": "5.56x45 FMJ",
        "ammo_cap": 30,
        "max_ammo": 30,
        "rpm": 915,
        "reload_rate": 3.5,
        "barrel_length": 20,
        "muzzle_velocity": 950,
        "weight": 3.50,
        "length": 39.5,
        "tags": {
            "chamber": True,
            "semi_auto_fire": True,
            "burst_fire": 3,
            "full_reload_only": True,
            "slide_stop": True,
        },
        "modules": {},
        "tier": 4
    },
    "M14 DMR": {
        "caliber": "7.62x51 FMJ",
        "ammo_cap": 20,
        "max_ammo": 20,
        "rpm": 750,
        "reload_rate": 4.5,
        "barrel_length": 22,
        "muzzle_velocity": 853,
        "weight": 4.2,
        "length": 44.3,
        "tags": {
            "chamber": True,
            "semi_auto_fire": True,
            "stripper_clip": 5,
            "full_reload": True,
            "slide_stop": True
        },
        "modules": {},
        "tier": 4
    },
    "M1 Carbine": {
        "caliber": ".30 Carbine",
        "ammo_cap": 15,
        "max_ammo": 15,
        "rpm": 150,
        "reload_rate": 3,
        "barrel_length": 17.75,
        "muzzle_velocity": 607,
        "weight": 2.4,
        "length": 35.6,
        "tags": {
            "chamber": True,
            "semi_auto_fire": True,
            "full_reload": True,
        },
        "modules": {},
        "tier": 2

    },
    "Marlin 1895 SBL": {
        "caliber": ".45-70 JHP",
        "ammo_cap": 6,
        "max_ammo": 6,
        "rpm": 75,
        "reload_rate": 8,
        "barrel_length": 19.1,
        "muzzle_velocity": 514,
        "weight": 3.3,
        "length": 37.25,
        "tags": {
            "lever_action": True,
            "single_round_load": True,
            "chamber": True,

        },
        "tier": 2

    }
}

weapons_data_bolt_rifles = {
	"Karabiner 102k": {
		"caliber": "7.92×57mm M.S.P.",
		"ammo_cap": 4,
        "max_ammo": 4,
		"rpm": 15,
		"reload_rate": 5,
        "barrel_length": 23.62,
        "muzzle_velocity": 878,
        "weight": 4.0,
        "length": 43.70,
        "tags": {
            "bolt_action": True,
            "controlled_feed": True,
            "single_round_load": True,
            "stripper_clip": 5,
        },
        "tier": 1
	},
    "M24 SWS": {
        "caliber": "7.62x51 FMJ",
        "ammo_cap": 5,
        "max_ammo": 5,
        "rpm": 20,
        "reload_rate": 4.5,
        "barrel_length": 24,
        "muzzle_velocity": 790,
        "weight": 5.4,
        "length": 43,
        "tags": {
            "bolt_action": True,
            "full_reload": True,
            "single_round_load": True,
        },
        "tier": 4
    }
}

weapons_data_sniper_rifles = {
    "Barrett M100": {
        "caliber": ".50 BMG Ball",
        "ammo_cap": 10,
        "max_ammo": 30,
        "rpm": 25,
        "reload_rate": 6,
        "barrel_length": 29,
        "muzzle_velocity": 838,
        "weight": 13.0,
        "length": 57,
        "tags": {},
        "tier": 4
    }
}

weapons_data_smg = {
    "APC9-PRO": {
        "caliber": "9x19 FMJ",
        "ammo_cap": 30,
        "max_ammo": 30,
        "rpm": 1080,
        "reload_rate": 2.5,
        "barrel_length": 6.9,
        "muzzle_velocity": 375,
        "weight": 2.5,
        "length": 23.5,
        "tags": {
            "chamber": True,
            "slide_stop": True,
            "full_reload_only": True,
            "full_auto": True,
            "semi_auto_fire": True,
            "burst_fire": 2

        },
        "tier": 3

    }
}

weapons_data_shotguns = {
    "Remington 870": {
        "caliber": "12G: Buckshot 00",
        "ammo_cap": 6,
        "max_ammo": 6,
        "rpm": 120,
        "reload_rate": 9,
        "barrel_length": 18.5,
        "weight": 7.2,
        "length": 38.5,
        "tags": {
            "chamber": True,
            "pump_action": True,
            "shotgun": True,
            "single_round_load": True
        },
        "tier": 2
    }
}

weapons_data = weapons_data_revolvers | weapons_data_rifles | weapons_data_bolt_rifles | weapons_data_sniper_rifles | weapons_data_pistols | weapons_data_smg | weapons_data_shotguns

attacks = {
    "bolt_action": "Прицельный выстрел",
    "lever_action": "Прицельный выстрел",
    "semi_auto_fire": "Прицельный выстрел",
    "full_auto": "Полная очередь",
    "burst_fire": "Обычная очередь",
    "shotgun": "Выстрел (дробовик)",
}

# добавляет недостающие параметрры оружия через расчеты
def weapons_stat_updater(weapon):
    weapon["ergonomics"] = round(weapon["weight"] * weapon["length"], 3)
    if "shotgun" in weapon["tags"]:
        weapon["bullet_impulse"] = round((caliber_data[weapon["caliber"]]['mass'] / 1000) * caliber_data[weapon["caliber"]]["muzzle_velocity"], 3)
    else:
        weapon["bullet_impulse"] = round((caliber_data[weapon["caliber"]]['mass'] / 1000) * weapon["muzzle_velocity"], 3) #формула - масса пули в кг умножить на скоррость (в м/с, но там и так такое), итог кг на метр в секунду
    weapon["recoil"] = round(max(0, weapon["bullet_impulse"] - weapon["weight"]), 3)
    if "shotgun" in weapon["tags"]:
        velocity = caliber_data[weapon["caliber"]]["muzzle_velocity"] / 10 #дробовики чет слишком точные, урежем для реализма
    else:
        velocity = weapon["muzzle_velocity"]
    # Эффективная дальность (метры) - длина ствола * на скорость снаряда / условное значение для нормализации.
    weapon["effective_range"] = round(weapon["barrel_length"] * velocity / 20)
    #print(weapon["ergonomics"], weapon["bullet_impulse"], weapon["recoil"], weapon["caliber"])
    return weapon

#mass в граммах (НЕ ГРАНАХ)
#true caliber в мм

caliber_data = {
    ".357 Magnum FMJ": {
        "mass": 10.25,
        "fragmentation_chance": 5,
        "ballistic_coefficient": 0.150,
        "true_caliber": 9.1,
        "armor_pierce": 1
    },
    "5.56x45 FMJ": {
        "mass": 4.02,
        "fragmentation_chance": 5,
        "ballistic_coefficient": 0.310,
        "true_caliber": 5.70,
        "armor_pierce": 1.1
    },
    ".22 LNR": {
        "mass": 2.59,
        "fragmentation_chance": 5,
        "ballistic_coefficient": 0.120,
        "true_caliber": 5.7,
        "armor_pierce": 1
	},
	"7.92×57mm M.S.P.": {
		"mass": 9.9,
		"fragmentation_chance": 5,
		"ballistic_coefficient": 0.565,
		"true_caliber": 8.22,
		"armor_pierce": 1
	},
    ".50 BMG Ball": {
        "mass": 42.83,
        "fragmentation_chance": 5,
        "ballistic_coefficient": 0.620,
        "true_caliber": 13.0,
        "armor_pierce": 3

    },
    "9x19 FMJ": {
        "mass": 7.45,
        "fragmentation_chance": 5,
        "ballistic_coefficient": 0.160,
        "true_caliber": 9.01,
        "armor_pierce": 1
    },
    "7.62x51 FMJ": {
        "mass": 10.0,
        "fragmentation_chance": 5,
        "ballistic_coefficient": 0.400,
        "true_caliber": 7.82,
        "armor_pierce": 1
    },
    ".30 Carbine": {
        "mass": 7.0,
        "fragmentation_chance": 5,
        "ballistic_coefficient": 0.116,
        "true_caliber": 7.82,
        "armor_pierce": 1
    },
    "12G: Buckshot 00": {
        "mass": 3.5,
        "fragmentation_chance": 5,
        "ballistic_coefficient": 0.060,
        "true_caliber": 8.38,
        "armor_pierce": 1,
        "muzzle_velocity": 404,
        "pellet_amount": 8
    },
    ".45-70 JHP": {
        "mass": 19.46,
        "fragmentation_chance": 5,
        "ballistic_coefficient": 0.171,
        "true_caliber": 11.6,
        "armor_pierce": 0.7

    }
}

# первое значение - толщина в эквиваленте обычной mild steel, второе - угол попадания, использовать для неравномерной брони и симуляции остановки
armor_bodyarmor = {
    "Whirlpool Soft Vest Light": {
        "tier": 2,
        "armor_class": "light",
        "weight": 2.4,
        "zones": {
            "thorax":  {"thickness": 4, "angle": 0},
            "abdomen": {"thickness": 2, "angle": 0},
        },
    },
    "Whirlpool Soft Vest Standard": {
        "tier": 2,
        "armor_class": "light",
        "weight": 3.1,
        "zones": {
            "thorax":  {"thickness": 6, "angle": 0},
            "abdomen": {"thickness": 4, "angle": 0},
        },
    },
    "Horsehead Defense Pro": {
        "tier": 3,
        "armor_class": "medium",
        "weight": 8.5,
        "zones": {
            "thorax":   {"thickness": 8,  "angle": 15},
            "abdomen":  {"thickness": 6,  "angle": 15},
            "left_arm": {"thickness": 4,  "angle": 0},
            "right_arm": {"thickness": 4, "angle": 0},
        },
    },
    "Horsehead Defense Titan+": {
        "tier": 4,
        "armor_class": "heavy",
        "weight": 14.0,
        "zones": {
            "thorax":    {"thickness": 10, "angle": 30},
            "abdomen":   {"thickness": 8,  "angle": 30},
            "pelvis":    {"thickness": 6,  "angle": 20},
            "left_arm":  {"thickness": 6,  "angle": 10},
            "right_arm": {"thickness": 6,  "angle": 10},
            "left_leg":  {"thickness": 5,  "angle": 10},
            "right_leg": {"thickness": 5,  "angle": 10},
        },
    },
}
armor_helmets = {
    "Whirlpool Low-Cut Helmet A1": {
        "tier": 2,
        "armor_class": "light",
        "weight": 1.2,
        "zones": {
            "head": {"thickness": 5, "angle": 35},
        },
    },
    "Whirlpool Low-Cut Helmet B0": {
        "tier": 3,
        "armor_class": "medium",
        "weight": 1.8,
        "zones": {
            "head": {"thickness": 8, "angle": 40},
        },
    },
}

for i in weapons_data:
    weapons_data[i] = weapons_stat_updater(weapons_data[i])
    #print(weapons_data[i]["effective_range"], i)
