import shuttles
import random
import string
import economy_items as item_data
import npc_generator as npc

def generate_number():
    letter1 = random.choice(string.ascii_uppercase)
    letter2 = random.choice(string.ascii_uppercase)
    number = random.randint(0, 9999)

    return f"{letter1}{letter2}-{number:04d}"

def fill_cargo(ship):
	ship_type = ship["specialty"]
	max_cargo = ship["storage_size"]
	if ship_type == "cargo":
		cargo = random.choice(list(item_data.base_items))
	elif ship_type == "science":
		cargo = random.choice(list(item_data.science_items))
	else:
		cargo = random.choice(list(item_data.base_items))

	return cargo

def create_shuttle(places):
	shuttle = {}
	shuttle["type"] = random.choice(list(shuttles.starting_shuttles.keys()))
	shuttle["transport"] = shuttles.starting_shuttles[shuttle["type"]]
	shuttle["transport"]["cargo"] = fill_cargo(shuttle["transport"])
	shuttle["registration"] = generate_number()
	shuttle["full_name"] = str(shuttle["type"]) + " " + str(shuttle["registration"])

	shuttle["captain"] = npc.get_npc()
	shuttle["people_on_board"] = 1 + random.randint(0, int(shuttle["transport"]["extra_crew"])) 
	
	shuttle["crew"] = {}
	shuttle["crew"][0] = shuttle["captain"]
	for i in range(shuttle["people_on_board"] - 1):
		shuttle["crew"][i + 1] = npc.get_npc()
	

	shuttle["start"] = random.choice(places)
	shuttle["destination"] = random.choice(places)

	shuttle["destination_covered"] = round(random.random(), 2)
	return shuttle

shuttle = create_shuttle(['Сосалово', "Ебалово"])
print(f"Это {shuttle["type"]}, регистрационный номер: {shuttle["registration"]}. На борту сейчас {shuttle['people_on_board']} членов экипажа, включая капитана судна {shuttle["captain"]["name"]}")
print(f"Специализация шаттла - {shuttle["transport"]["specialty"]}, он перевозит {shuttle["transport"]["cargo"]} и везет их ")

for i in range(len(shuttle['crew'])):
	print(f"{i}: {shuttle['crew'][i]["name"]}, {shuttle['crew'][i]["race"]}, {shuttle['crew'][i]["age"]} год, {shuttle['crew'][i]["personality"]}. Должность {shuttle['crew'][i]["job"]}")