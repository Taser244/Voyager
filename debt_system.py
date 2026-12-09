import player
from datetime import date, timedelta, datetime

def create_loan(date, amount):
	loan = {}
	loan["loan_id"] = 0
	loan["date_given"] = date
	loan["loan_giver"] = "United Galactic Bank"
	loan["loan_time"] = 365 # ТОЛЬКО В ДНЯХ
	loan["loan_amount"] = amount
	loan["loan_interest_rate"] = 4 # процент годовых
	loan["loan_paid"] = 0
	loan["loan_schedule"] = 30 # ТОЛЬКО В ДНЯХ
	local_date = datetime.strptime(date, "%d.%m.%Y")
	loan["payment_dates"] = []
	for i in range(loan["loan_time"] // loan["loan_schedule"]):
		payment_date = local_date + timedelta(days=loan["loan_schedule"] * i)
		payment_date = payment_date.strftime("%d.%m.%Y")
		loan["payment_dates"].append(payment_date)
	loan["payment_plan"] = loan["loan_time"] // loan["loan_schedule"]
	
	return loan

def loan_payment(loan, current_date):
    current_date = datetime.strptime(current_date, "%d.%m.%Y")

    for payment_date in loan["payment_dates"][:]:
        payment_date = datetime.strptime(payment_date, "%d.%m.%Y")

        if current_date >= payment_date:
            # Расчёт платежа
            months = len(loan["payment_dates"])
            current_interest_pay = round((int(loan['loan_amount']) // months) * (loan["loan_interest_rate"] / 100))
            payment = round((int(loan["loan_amount"]) / months) + current_interest_pay)
            player.money -= payment
            loan["loan_paid"] += payment
            player.money = round(player.money)
            print(payment, current_interest_pay, player.money)
            # Убираем уже обработанную дату
            loan["payment_dates"].remove(payment_date.strftime("%d.%m.%Y"))



"""
структура словаря долгов такая:

КРЕДИТ:

loan = 
{
	"loan_id": айди кредита
	"date_given": Дата получения,
	"loan_giver": Тот кто выдал кредит.
	"loan_time": время на сколько дали, например 365 дней (всегда делать в днях)
	"loan_amount": Сколько денег выдано,
	"loan_interest_rate": Процентная ставка (расчет от года),
	"loan_paid": "сколько было выплачено"
	"load_schedule": как часто проходит оплата, собирается из значения и типа времени (5, days; 2, months)

}

"""