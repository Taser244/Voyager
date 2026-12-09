#для bone - fine -> slightly_damaged -> heavy_damaged -> broken -> destroyed
#для tissues - fine -> bruised -> bleeding -> heavy_bleeding -> arterial_bleeding -> torn_apart
#для всего остального - fine -> bruised -> bleeding -> ripped -> destroyed
import random

def generate_body_human():
	body = {
		"status": "alive", #dead/unconscious
		"blood": 5000, #mL
		"pain_level": 0.0,
		"normal_blood_level": 5000,
		"head": {
            "size": "small",
			"forehead": {"skull": {"status": "fine", "brain": "fine"}},
			"eyes": {"size":"very_small", "left_eye": "fine", "right_eye": "fine"},
			"jaws": {"size":"very_small", "status":"fine"}
			},
		"thorax": {
            "size": "big",
			"left_side": {"leftside_ribcage": {"status": "fine", "left_lung": "fine"}},
			"right_side": {"rightside_ribcage": {"status": "fine", "right_lung": "fine", "heart": "fine"}}
			},
		"left_arm": {
            "size": "medium",
			"upper_arm": {"bone": "fine", "tissues": "fine"},
			"forearm": {"bone": "fine", "tissues": "fine"},
			"hand": {"size": "small", "bone": "fine", "tissues": "fine", "palm": "fine"}
			},
		"right_arm": {
            "size": "medium",
			"upper_arm": {"bone": "fine", "tissues": "fine"},
			"forearm": {"bone": "fine", "tissues": "fine"},
			"hand": {"size": "small", "bone": "fine", "tissues": "fine", "palm": "fine"}
			},
		"abdomen": {
            "size": "big",
			"upper_stomach": {"tissues": "fine"},
			"centre_stomach": {"tissues": "fine"},
			"lower_stomach": {"tissues": "fine"},
			},
		"pelvis": {
            "size": "big",
			"greater_pelvis": {"bone": "fine", "tissues": "fine"},
			"lesser_pelvis": {"bone": "fine", "tissues": "fine"}
			},
		"left_leg": {
            "size": "medium",
			"thigh": {"bone": "fine", "tissues": "fine"},
			"knee": {"size": "very_small", "bone": "fine", "tissues": "fine"},
			"lower_leg": {"bone": "fine", "tissues": "fine"},
			"foot": {"size": "very_small", "bone": "fine", "tissues": "fine"}
			},
		"right_leg": {
            "size": "medium",
			"thigh": {"bone": "fine", "tissues": "fine"},
			"knee": {"size": "very_small", "bone": "fine", "tissues": "fine"},
			"lower_leg": {"bone": "fine", "tissues": "fine"},
			"foot": {"size": "very_small", "bone": "fine", "tissues": "fine"}
			},
		}
	return body

	
limbs = {"left_arm", "right_arm","left_leg", "right_leg","abdomen", "pelvis",}

# Правила для зон, где повреждение зависит от силы удара
damage_rules = {
    ("head", "forehead"): {
        "threshold": 20,
        "target": "skull",
        "below": {"status": "slightly_damaged"},
        "above": {"status": "broken","brain": "damaged",},
    },
    ("thorax", "left_side"): {
        "threshold": 50,
        "target": "leftside_ribcage",
        "below": {"status": "slightly_damaged"},
        "above": {"status": "broken","left_lung": "bleeding",},
    },
    ("thorax", "right_side"): {
        "threshold": 50,
        "target": "rightside_ribcage",
        "below": {"status": "slightly_damaged"},
        "above": {"status": "broken","right_lung": "bleeding","heart": "destroyed",},
    },
}

limbs_tissues_damage_dict = {
	"bruised": 0,
	"heavy_bruised": 15,
	"bleeding": 150,
	"heavy_bleeding": 500,
	"arterial_bleeding": 800,
	"destroyed": 2000
	}

limbs_bones_damage_dict = {
	"fissured": 0,
	"heavy_fissured": 200,
	"fractured": 500,
	"broken": 1000,
	"shattered": 2000,
	}

limbs_tissues_bloodloss = {
	"bruised": 5,
	"heavy_bruised": 30,
	"bleeding": 250,
	"heavy_bleeding": 600,
	"arterial_bleeding": 1500,
	"destroyed": 2000
	}


#я забыл как оно работает но оно работает
def update_body(body):
    def count_word(data, target):
        count = 0

        if isinstance(data, dict):
            for key, value in data.items():
                count += count_word(key, target)
                count += count_word(value, target)

        elif isinstance(data, (list, tuple, set, frozenset)):
            for item in data:
                count += count_word(item, target)

        elif isinstance(data, str):
            if data == target:
                count += 1

        return count

    limb_damages = {}
    bone_damages = {}
    limb_bloodloss = 0

    # Подсчёт повреждений тканей и костей.
    for damage in limbs_tissues_damage_dict:
        limb_damages[damage] = count_word(body, damage)

    for damage in limbs_bones_damage_dict:
        bone_damages[damage] = count_word(body, damage)



    # Расчёт кровопотери.
    for damage, count in limb_damages.items():
        if count:
            limb_bloodloss += (limbs_tissues_bloodloss[damage] * count)

    # Применение кровопотери.
    body["blood"] = max(0, body["blood"] - limb_bloodloss)

    normal_blood = body["normal_blood_level"]
    blood = body["blood"]

    # Сбор данных о повреждениях жизненно важных органов.
    head = body.get("head", {})
    forehead = head.get("forehead", {})
    skull = forehead.get("skull", {})

    thorax = body.get("thorax", {})
    left_side = thorax.get("left_side", {})
    right_side = thorax.get("right_side", {})

    left_ribcage = left_side.get("leftside_ribcage", {})
    right_ribcage = right_side.get("rightside_ribcage", {})

    brain = skull.get("brain", "fine")
    heart = right_ribcage.get("heart", "fine")
    left_lung = left_ribcage.get("left_lung", "fine")
    right_lung = right_ribcage.get("right_lung", "fine")

    # Проверка повреждений мозга.
    if brain == "damaged":
        body["status"] = "dead"
        return body

    # Повреждения сердца.
    if heart in ("damaged", "destroyed", "shattered"):
        body["status"] = "dead"
        return body

    # Тяжёлые повреждения лёгких.
    if left_lung in ("destroyed", "damaged") and \
       right_lung in ("destroyed", "damaged"):
        body["status"] = "dead"
        return body

    # Проверка критической кровопотери.
    if blood <= 0:
        body["status"] = "dead"
        return body

    if blood < normal_blood * 0.2:
        body["status"] = "dead"
        return body

    # Потеря сознания вследствие кровопотери.
    if blood < normal_blood * 0.4:
        body["status"] = "unconscious"

    # Обнаружение повреждений костей.
    severe_bone_damage = (bone_damages.get("shattered", 0)+ bone_damages.get("broken", 0))

    fractured_bones = bone_damages.get("fractured", 0)

    # Множественные тяжёлые переломы могут приводить
    if severe_bone_damage >= 3:
        body["status"] = "unconscious"

    if fractured_bones >= 4:
        body["status"] = "unconscious"

    # Проверка общего количества повреждений тканей.
    heavy_bleeding = limb_damages.get("heavy_bleeding", 0)
    arterial_bleeding = limb_damages.get("arterial_bleeding", 0)
    destroyed_tissues = limb_damages.get("destroyed", 0)

    if arterial_bleeding >= 2 and body["status"] == "alive":
        body["status"] = "unconscious"

    if destroyed_tissues >= 3 and body["status"] == "alive":
        body["status"] = "unconscious"

    # Дополнительная проверка тяжёлых повреждений грудной клетки.
    if (
        left_ribcage.get("status") in ("broken", "shattered", "destroyed")
        and right_ribcage.get("status") in ("broken", "shattered", "destroyed")
        and body["status"] == "alive"
    ):
        body["status"] = "unconscious"

    return body
	#return {"tissues": limb_damages, "bones": bone_damages, "bloodloss": limb_bloodloss}

#в целом норм
def damage_calc(dmg, type=None, level=None):
    if type == "tissues":
        levels = sorted(limbs_tissues_damage_dict.items(), key=lambda item: item[1])
    elif type == "bone":
        levels = sorted(limbs_bones_damage_dict.items(), key=lambda item: item[1])

    if "dmg_amount" in level:
    	dmg += level['dmg_amount']

    for i in range(len(levels) - 1):
        name, threshold = levels[i]
        next_name, next_threshold = levels[i + 1]

        if dmg < next_threshold:
            return {"damage_level": name, "dmg_amount": dmg}#{"level": name,"progress": max(0.0, min(1.0, progress)),"next_level": next_name}

    return {"level": levels[-1][0]}


def add_wounds(dmg, body, region):
    part, area = region
    target = body[part][area]

    # Общие правила для конечностей
    if part in limbs:
        target["tissues"] = damage_calc(dmg, "tissues", target["tissues"])
        print(target["tissues"])
        if "bone" in target:
        	target["bone"] = damage_calc(dmg, "bone", target["bone"])

        return body
    #ВСЕ ЧТО НИЖЕ ПЕРЕДЕЛАТЬ ПОД ТО, КАК СДЕЛАНО ВЫШЕ
    # Глаза
    if (part, area) == ("head", "eyes"):
        eye = random.choice([x for x in target if x != "size"])
        target[eye] = "damaged"
        return body

    # Челюсть
    if (part, area) == ("head", "jaws"):
        body[part][area]["status"] = "damaged"
        return body

    # Остальные зоны, описанные в конфигурации
    rule = damage_rules.get((part, area))

    if rule:
        organ = target[rule["target"]]

        if dmg < rule["threshold"]:
            wounds = rule["below"]
        else:
            wounds = rule["above"]

        organ.update(wounds)

    return body


#body = generate_body_human()
#body = add_wounds(880, body, ["thorax", "left_side"])
#body = add_wounds(110, body, ["left_leg","knee"])
#body = add_wounds(310, body, ["head","eyes"])
#body = add_wounds(5, body, ["abdomen","lower_stomach"])

#update_body(body)

#print(body["status"])
#print(body["head"])
#body_zones = []


#print(body_zones)
#for i in body_zones:
	#print(list(body[i]))