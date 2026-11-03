import argparse
import time

from aggregate import milk_daily, save_mart, soil_daily, weighted_yield
from clean import clean_harvest, clean_milk, clean_soil, save_clean
from config import CONTROL, INCOMING
from generate_data import generate
from ingest import ingest, read_raw


def run(control=False, days=7):
    start = time.time()
    if control:
        source = CONTROL
        print("Используются данные контрольного примера")
    else:
        print(f"1. Генерация тестовых данных за {days} сут.")
        generate(days)
        source = INCOMING

    load_id, counts = ingest(source)
    print(f"2. Загрузка в зону raw, номер загрузки {load_id}:", counts)

    fields = read_raw("fields", load_id)
    soil, anomalies, stats = clean_soil(read_raw("soil_readings", load_id))
    milk = clean_milk(read_raw("milk", load_id))
    harvest = clean_harvest(read_raw("harvest", load_id), fields)
    save_clean({"soil": soil, "milk": milk, "harvest": harvest})
    print("3. Очистка показаний датчиков:", stats)

    save_mart({"soil_daily": soil_daily(soil), "yield_by_crop": weighted_yield(harvest),
               "milk_daily": milk_daily(milk), "anomalies": anomalies})
    print(f"4. Витрины сохранены в зону mart. Аномалий найдено: {len(anomalies)}")
    print(f"Готово за {time.time() - start:.1f} с")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Конвейер обработки данных АО «Заречье»")
    parser.add_argument("--control", action="store_true", help="обработать данные контрольного примера")
    parser.add_argument("--days", type=int, default=7, help="число суток тестовых данных")
    args = parser.parse_args()
    run(args.control, args.days)
