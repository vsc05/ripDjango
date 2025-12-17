# lab8/app/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from concurrent import futures

import time
import requests
import json # Для отправки JSON-тела

# --- Конфигурация ---
# URL для отправки обратного PUT-запроса на Go-сервер для финального обновления
# Вам нужно заменить адрес на актуальный адрес вашего Go-сервера!
GO_CALLBACK_URL = "http://localhost:8080/api/bidUPS/updateups" 
INTER_SERVICE_TOKEN = "SECRET_8B"
# Пул потоков для выполнения долгих задач
executor = futures.ThreadPoolExecutor(max_workers=4) # Увеличим max_workers для потенциальной обработки

# --- Асинхронная задача вычисления ---
def calculate_power_for_bid(bid_id, moderator_id, incoming_current, components_data):
    """
    Выполняет вычисления по скорректированной формуле:
    calculated_power = battery_life * ((incoming_current * power) / (coeff * 100)) * count
    """
    import math
    
    # Имитируем задержку для демонстрации асинхронности
    time.sleep(10) 

    results = []
    
    # Конвертируем входящую мощность в float для вычислений
    incoming_current_float = float(incoming_current) 
    
    for calc_record in components_data:
        # Извлекаем данные с учетом регистра:
        calc_id = calc_record['ID'] 
        battery_life = float(calc_record['BatteryLife'])
        count = float(calc_record['Count']) 
        
        component = calc_record['component']
        power = float(component['power'])
        coeff = float(component['coeff']) 
        
        
        # --- НОВАЯ СКОРРЕКТИРОВАННАЯ ФОРМУЛА РАСЧЕТА ---
        calculated_power = 0
        
        # Знаменатель: coeff * 100
        denominator = coeff * 1000
        
        if denominator != 0:
            # Числитель: (incoming_current * power)
            numerator = incoming_current_float * power
            
            # Внутренняя часть: (Числитель / Знаменатель) * count
            inner_term = (numerator / denominator) * count
            
            # Финальный расчет: battery_life * inner_term
            calculated_power_float = battery_life * inner_term
            
            # Результат должен быть int
            calculated_power = int(math.ceil(calculated_power_float))
        
        # --- КОНЕЦ ФОРМУЛЫ ---
        
        print(f"BID {bid_id}, CalcID {calc_id}: Power={calculated_power}")
        
        results.append({
            "calc_id": calc_id,
            "calculated_power": calculated_power
        })
        
    return {
        "bid_id": bid_id,
        "results": results,
        "moderator_id_final": moderator_id
    }

# --- Коллбэк для отправки результата обратно в Go ---
def calculation_callback(task):
    """
    Вызывается после завершения calculate_power_for_bid. Отправляет PUT-запрос в Go.
    """
    try:
        result = task.result()
        print(f"✅ Расчеты завершены для BID {result['bid_id']}. Отправка колбэка.")
    except futures._base.CancelledError:
        return
    except Exception as e:
        print(f"❌ Ошибка при выполнении фоновой задачи: {e}")
        # Здесь должна быть логика уведомления о сбое (логи, письмо и т.д.)
        return

    try:
        # 1. ДОБАВЛЕНИЕ ЗАГОЛОВКА АВТОРИЗАЦИИ
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {INTER_SERVICE_TOKEN}' # Формат, ожидаемый Go-сервисом
        }
        
        # 2. Отправка PUT-запроса с заголовком
        response = requests.put(
            GO_CALLBACK_URL, 
            data=json.dumps(result), 
            headers=headers, 
            timeout=5
        )
        response.raise_for_status() # Вызовет исключение для кодов 4xx/5xx
        print(f"✅ Колбэк успешно отправлен на Go-сервер. Статус: {response.status_code}")
    except requests.exceptions.HTTPError as e:
        # Обработка ошибки 403 Unauthorized, если токен не совпал
        if e.response.status_code == 403:
            print(f"❌ Ошибка авторизации: Токен межсервисного доступа отклонен.")
        else:
            print(f"❌ HTTP Ошибка при отправке колбэка: {e}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка соединения при отправке PUT-колбэка: {e}")

# --- Обработчик POST-запроса от Go-сервера ---
@api_view(['POST'])
def start_calculation(request):
    """
    Принимает полную структуру заявки от Go-сервера и запускает расчеты.
    """
    required_keys = ["application_id", "moderator_id_final", "incoming_current", "components"]
    
    if not all(key in request.data for key in required_keys):
         return Response(
             {"error": "Неверный формат данных. Требуются: application_id, moderator_id_final, incoming_current, components"},
             status=status.HTTP_400_BAD_REQUEST
         )
         
    application_id = request.data["application_id"]
    moderator_id = request.data["moderator_id_final"]
    incoming_current = request.data["incoming_current"]
    components_data = request.data["components"]

    print(f"🚀 Запуск асинхронных расчетов для BID: {application_id}")

    # 1. Запуск "долгой" задачи в фоновом потоке
    task = executor.submit(
        calculate_power_for_bid, 
        application_id, 
        moderator_id,
        incoming_current,
        components_data
    )
    
    # 2. Добавление коллбэка, который выполнится после завершения задачи
    task.add_done_callback(calculation_callback)
    
    # 3. Немедленный ответ Go-серверу
    return Response(
        {"message": "Расчеты запущены асинхронно. Ожидайте колбэка."},
        status=status.HTTP_202_ACCEPTED 
    )