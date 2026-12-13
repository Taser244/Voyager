import math
import weapons_database as data


#player_gun = "APC9-PRO"
#player_gun_stats = {'name': player_gun} | data.weapons_data[player_gun] | data.caliber_data[data.weapons_data[player_gun]["caliber"]]



def calculate_ballistics(mass_g, velocity_mps, bc, target_distance_m, dt=0.0001, rho = 1.225, player_gun_stats=None):
    """
    Расчет баллистики пули по модели G1 (метод численного интегрирования).
    
    :param mass_g: Масса пули в граммах (например, 10.24 г для .357 Mag)
    :param velocity_mps: Начальная скорость в метрах в секунду
    :param bc: Баллистический коэффициент (G1)
    :param target_distance_m: Дистанция расчета в метрах (например, 100)
    :param dt: Шаг времени симуляции в секундах (чем меньше, тем точнее)
    """
    # Перевод системных единиц в СИ для физических расчетов
    mass_kg = mass_g / 1000.0
    v = velocity_mps #* 0.3048  # переводим fps в м/с (если на входе м/с, убрать умножение)
    
    # Константы окружающей среды (Стандартная атмосфера ICAO)
    #rho = 1.225  # плотность воздуха на уровне моря, кг/м³ УСТАНАВЛИВАЕТСЯ ПРИ ВЫЗОВЕ, МЕНЯТЬ ПО ЖЕЛАНИЮ
    
    # Переменные симуляции
    distance = 0.0  # текущая дистанция в метрах
    t = 0.0         # текущее время в секундах
    
    # Начальная энергия (Дж)
    initial_energy = 0.5 * mass_kg * (v ** 2)
    G1_TABLE = [
            (0.00, 0.2629),
            (0.20, 0.2344),
            (0.40, 0.2104),
            (0.50, 0.2032),
            (0.60, 0.2034),
            (0.70, 0.2165),
            (0.80, 0.2437),
            (0.85, 0.2687),
            (0.90, 0.3002),
            (0.95, 0.3404),
            (1.00, 0.3894),
            (1.05, 0.4478),
            (1.10, 0.5134),
            (1.15, 0.5807),
            (1.20, 0.6436),
            (1.30, 0.7404),
            (1.40, 0.7980),
            (1.50, 0.8220),
            (1.60, 0.8200),
            (1.70, 0.8010),
            (1.80, 0.7740),
            (1.90, 0.7440),
            (2.00, 0.7140),
            (2.20, 0.6540),
            (2.40, 0.6000),
            (2.60, 0.5620),
            (2.80, 0.5400),
            (3.00, 0.5340),
            (3.20, 0.5400),
            (3.50, 0.5630),
            (4.00, 0.6140),
            (5.00, 0.6840),
        ]


    def g1_drag(mach):
        """Линейная интерполяция Cd по таблице G1."""
        if mach <= G1_TABLE[0][0]:
            return G1_TABLE[0][1]
        if mach >= G1_TABLE[-1][0]:
            return G1_TABLE[-1][1]
        # Бинарный поиск был бы быстрее, но таблица маленькая — линейный проход ок
        for i in range(1, len(G1_TABLE)):
            m1, cd1 = G1_TABLE[i]
            if mach <= m1:
                m0, cd0 = G1_TABLE[i - 1]
                # Линейная интерполяция между (m0, cd0) и (m1, cd1)
                k = (mach - m0) / (m1 - m0)
                return cd0 + k * (cd1 - cd0)
        return G1_TABLE[-1][1]

    while distance < target_distance_m:
        # 1. Аппроксимация коэффициента драг-функции G1 (зависит от числа Маха)
        # Скорость звука принята за 340.3 м/с
        mach = v / 340.3
        
        cd = g1_drag(mach)
        
        # Сила сопротивления на единицу массы (ускорение замедления)
        deceleration = (math.pi / 8) * rho * (v ** 2) * cd / (bc * 703.07) # Базовый баллистический шаг
        
        # 3. Изменение параметров за шаг времени dt (Интегрирование Эйлера)
        v -= deceleration * dt
        distance += v * dt
        t += dt
        
        # Страховка от бесконечного цикла, если пуля остановилась
        if v <= 0:
            break

    # Итоговая энергия на целевой дистанции
    final_energy = 0.5 * mass_kg * (v ** 2)
    energy_loss = (initial_energy - final_energy)
    energy_loss_percent = (energy_loss / initial_energy) * 100

    return {
        "mass": mass_g,
        "start_velocity": round(velocity_mps, 1), #начальная скоррость на старте полета
        "end_velocity": round(v, 1), #скоррость после прохождения дистанции
        "start_energy": round(initial_energy, 1), #начальная энергия
        "impact_energy": round(final_energy, 1), #энергия после прохождения дистанции
        "energy_loss": round(energy_loss), #потеря энергии после прохождения дистанции
        "energy_loss_percent": round(energy_loss_percent, 2), #потеря энергии в процентах
        "flight_time (сек)": round(t, 3), #время полета в секундах
        "BulletWeapon_data": player_gun_stats 
    }


def calculate_pen(result, armor=1, angle=0, armor_coeff=14.0):

    def effective_thikness(thinkness_mm, angle, type=None):
        return thinkness_mm / math.cos(math.radians(angle))

    effective_thickness = effective_thikness(armor, angle)
    player_gun_stats = result['BulletWeapon_data']
    
    # расчет пробития говно которое надо будет потом переделать, но пока работает и похуй
    energy_need_to_pen = armor_coeff * player_gun_stats["true_caliber"] * (effective_thickness**1.5) // player_gun_stats["armor_pierce"]

    #armor_pen = calculate_ballistics(mass_g=player_gun_stats["mass"], velocity_mps=result['end_velocity'], bc=player_gun_stats['ballistic_coefficient'], target_distance_m=effective_thickness/1000, rho=7850)
    #print(armor_pen)
    #ПРО armor_pen забыли, оставлю в коменте на всякий но расчет энергии получается спокойно и без него
    #расчет потери энергии от пули в теле человека, rho=1036 это средняя плотность человеческого тела, дистанция в .20 это 20см УСЛОВНОЙ дистанции пули внутри тела

    energy_left = max(0, result['impact_energy'] - energy_need_to_pen)
    velocity_left = math.sqrt(2 * energy_left / result["mass"] * 1000)

    #print(energy_left, velocity_left)

    if energy_left > 0:
        body_pen = calculate_ballistics(mass_g=player_gun_stats["mass"], velocity_mps=velocity_left, bc=player_gun_stats['ballistic_coefficient'], target_distance_m=0.20, rho=1036)
        dmg = body_pen["energy_loss"]
        endpoint = [True, dmg]
        return endpoint#f"Оружие: {player_gun_stats['name']}, стартоваясила: {result["start_energy"]}. Сила удара об броню: {armor_pen['start_energy']}, нужно для пробития {energy_need_to_pen}, у пули осталось {energy_left} энергии, сила удара об тело: {body_pen["start_energy"]} на скорости {body_pen["start_velocity"]}, энергия переданная в тело: {body_pen["energy_loss"]}"
    else:
        endpoint = [False]
        return endpoint#f"Оружие: {player_gun_stats['name']}. Сила удара {result['impact_energy']}, толщина брони - {effective_thickness} мм, нужно для пробития {round(energy_need_to_pen)}.Нет пробития"

distance = 100
#result = calculate_ballistics(mass_g=player_gun_stats["mass"], velocity_mps=player_gun_stats['muzzle_velocity'], bc=player_gun_stats['ballistic_coefficient'], target_distance_m=distance)
#print(result)

#print(list(data.weapons_data.keys()))


# переписать логику с привязкой дульной скорости и энергии к длине ствола и перенести архитектуру из пули в оружие

def shot(player_gun_stats, armor=0, distance=10, angle=0):
    ballistics = calculate_ballistics(mass_g=player_gun_stats["mass"], velocity_mps=player_gun_stats['muzzle_velocity'], bc=player_gun_stats['ballistic_coefficient'], target_distance_m=distance, player_gun_stats=player_gun_stats)
    pen = calculate_pen(ballistics, armor, angle)
    #print(ballistics, pen)
    return pen
    #print(pen)

#print(shot(player_gun_stats, armor=5, distance=40, angle=30))
#for i in list(data.weapons_data.keys()):
    #player_gun = i
    #player_gun_stats = {'name': player_gun} | data.weapons_data[player_gun] | data.caliber_data[data.weapons_data[player_gun]["caliber"]]
    #print(shot(player_gun_stats, armor=1))