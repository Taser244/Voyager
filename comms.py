import random

freq_range_dict = {
				"Разговоры": {
					"min_freq": 5.0,
					"max_freq": 8.0,
					"desc": "Общий диапазон для общения"
					},
				"Экстренные сигналы": {
					"min_freq": 11.0,
					"max_freq": 12.0,
					"desc": "Диапазон для подачи сигнала бедствия"
					},
				}


signal_types = ["normal", "goida"]

texts = [
    "ХУЙ СОСИ.",
    "Мужики кто в тарков?",
    "А че у меня шаттл такой БРБРБРБР делает?",
    "Пива хочу кто поможет доставить?",
    "Сука мне топливо слили я заглох и мне в меня метеор летит помогите.",
]

signals = []

def generate_signal():
	signal = {}
	signal["type"] = random.sample(signal_types, 1)
	signal["freq_range"] = random.choice(list(freq_range_dict.keys()))
	min_freq = freq_range_dict[signal["freq_range"]]["min_freq"]
	max_freq = freq_range_dict[signal["freq_range"]]["max_freq"]
	freq = round(random.uniform(min_freq, max_freq), 2)
	signal["freq"] = freq
	signal["text"] = random.choice(texts)

	return signal

for i in range(5):
	signal = generate_signal()
	signals.append(signal)