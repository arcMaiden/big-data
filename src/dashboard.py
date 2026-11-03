import duckdb
import pandas as pd
import streamlit as st

from config import MART
from sizing import daily_volume, sizing_table, storage_volume


def query(sql):
    return duckdb.sql(sql.replace("@mart", str(MART).replace("\\", "/"))).df()


st.set_page_config(page_title="АО «Заречье» – аналитика", layout="wide")
st.title("Аналитическая панель АО «Заречье»")

if not (MART / "soil_daily.parquet").exists():
    st.warning("Витрины не найдены. Сначала запустите конвейер: uv run python src/main.py")
    st.stop()

soil = query("SELECT * FROM '@mart/soil_daily.parquet' ORDER BY date, field_id")
soil["date"] = pd.to_datetime(soil["date"]).dt.date
tab_soil, tab_yield, tab_milk, tab_anom, tab_size = st.tabs(
    ["Почва", "Урожайность", "Ферма", "Аномалии", "Объём хранилища"])

with tab_soil:
    fields = sorted(soil["field_id"].unique())
    chosen = st.multiselect("Поля", fields, default=fields[:3])
    part = soil[soil["field_id"].isin(chosen)]
    c1, c2, c3 = st.columns(3)
    c1.metric("Средняя влажность, %", f"{part['moisture'].mean():.2f}" if len(part) else "–")
    c2.metric("Средняя температура, °C", f"{part['temperature'].mean():.2f}" if len(part) else "–")
    c3.metric("Учтено показаний", int(part["readings"].sum()))
    st.subheader("Средняя за сутки влажность почвы, %")
    st.line_chart(part.assign(date=part["date"].astype(str)).pivot(index="date", columns="field_id", values="moisture"))
    st.dataframe(part.rename(columns={"field_id": "Поле", "date": "Дата", "moisture": "Влажность, %",
                                      "temperature": "Температура, °C", "readings": "Показаний"}),
                 hide_index=True, use_container_width=True)

with tab_yield:
    y = query("SELECT * FROM '@mart/yield_by_crop.parquet' ORDER BY area_ha DESC")
    st.subheader("Средневзвешенная урожайность по культурам")
    st.bar_chart(y.set_index("crop")["weighted_yield"])
    st.dataframe(y.rename(columns={"crop": "Культура", "fields": "Полей", "area_ha": "Площадь, га",
                                   "weighted_yield": "Средневзвешенная, ц/га", "simple_mean": "Простое среднее, ц/га",
                                   "gross_t": "Валовой сбор, т"}), hide_index=True, use_container_width=True)

with tab_milk:
    m = query("SELECT * FROM '@mart/milk_daily.parquet' ORDER BY date")
    m["date"] = pd.to_datetime(m["date"]).dt.date
    c1, c2 = st.columns(2)
    c1.metric("Надой за последние сутки, кг", f"{m['total_kg'].iloc[-1]:,.1f}".replace(",", " "))
    c2.metric("Средний надой на корову, кг", f"{m['per_cow_kg'].iloc[-1]:.2f}")
    st.subheader("Суточный надой по стаду, кг")
    st.bar_chart(m.assign(date=m["date"].astype(str)).set_index("date")["total_kg"])

with tab_anom:
    a = query("SELECT sensor_id, field_id, ts, moisture, temperature, reason FROM '@mart/anomalies.parquet' ORDER BY ts")
    st.metric("Отбраковано показаний", len(a))
    st.dataframe(a.rename(columns={"sensor_id": "Датчик", "field_id": "Поле", "ts": "Время",
                                   "moisture": "Влажность, %", "temperature": "Температура, °C", "reason": "Причина"}),
                 hide_index=True, use_container_width=True)

with tab_size:
    st.subheader("Калькулятор объёма хранилища, формулы (1.1) и (1.2)")
    c1, c2, c3, c4 = st.columns(4)
    n = c1.number_input("N, источников", value=200, min_value=1)
    f = c2.number_input("f, записей в сутки", value=96.0, min_value=0.0)
    s = c3.number_input("s, байт на запись", value=100, min_value=1)
    t = c4.number_input("T, суток хранения", value=365, min_value=1)
    v_day = daily_volume(n, f, s)
    c1, c2 = st.columns(2)
    c1.metric("Суточный объём, МБ", f"{v_day / 1e6:.2f}")
    c2.metric("Объём хранилища, МБ", f"{storage_volume(v_day, t) / 1e6:.2f}")
    st.subheader("Расчёт для АО «Заречье» на 5 лет")
    st.dataframe(pd.DataFrame(sizing_table(), columns=["Источник", "V сут, МБ", "V за 5 лет, ГБ"]),
                 hide_index=True, use_container_width=True)
