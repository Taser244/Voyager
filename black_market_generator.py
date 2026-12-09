import random
# название
# содержимое
# Откуда достали
# Цена покупки
# Цена продажи
# Риск 

def create_offer():
	offer = {}
	offer["id"] = random.randint(100, 999) 
	offer["name"] = "Странный груз"
	return offer