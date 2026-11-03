from config import K_C, K_R, K_RES

SOURCES = [
    ("Почвенные датчики", 200, 96, 100),
    ("Метеостанции", 3, 144, 200),
    ("Техника (ГЛОНАСС/GPS, CAN-шина)", 24, 7200, 150),
    ("Учёт надоя в доильном зале", 600, 2, 300),
    ("Датчики активности животных", 800, 96, 50),
    ("Спутниковые снимки NDVI", 1, 0.2, 2_000_000),
    ("Выгрузки из 1С", 1, 5000, 500),
]


def daily_volume(n, f, s):
    return n * f * s


def storage_volume(v_day, t_days, k_r=K_R, k_res=K_RES, k_c=K_C):
    return v_day * t_days * k_r * (1 + k_res) / k_c


def sizing_table(t_days=1825):
    rows = []
    for name, n, f, s in SOURCES:
        v_day = daily_volume(n, f, s)
        rows.append((name, round(v_day / 1e6, 2), round(storage_volume(v_day, t_days) / 1e9, 2)))
    return rows


if __name__ == "__main__":
    for row in sizing_table():
        print(*row, sep="\t")
