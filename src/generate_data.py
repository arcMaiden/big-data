import numpy as np
import pandas as pd

from config import INCOMING

CROPS = {"Озимая пшеница": 50, "Яровой ячмень": 40, "Кукуруза на силос": 300, "Многолетние травы": 250}


def make_fields(rng, n_fields=25, total_area=5000):
    shares = rng.dirichlet(np.ones(n_fields) * 5)
    areas = np.round(shares * total_area, 1)
    areas[-1] = round(total_area - areas[:-1].sum(), 1)
    crops = rng.choice(list(CROPS), size=n_fields)
    return pd.DataFrame({"field_id": [f"F{i + 1:02d}" for i in range(n_fields)],
                         "crop": crops, "area_ha": areas})


def make_harvest(rng, fields):
    base = fields["crop"].map(CROPS)
    yields = np.round(base * rng.normal(1.0, 0.1, len(fields)), 1)
    return pd.DataFrame({"field_id": fields["field_id"], "yield_c_ha": yields})


def make_soil(rng, fields, days, sensors_per_field=8, per_day=96, start="2026-10-01"):
    ts = pd.date_range(start, periods=days * per_day, freq="15min")
    hours = ts.hour.values + ts.minute.values / 60
    rows = []
    for _, f in fields.iterrows():
        field_moisture = rng.uniform(18, 32)
        for s in range(sensors_per_field):
            sensor = f"{f.field_id}-S{s + 1}"
            moisture = field_moisture + rng.normal(0, 0.3, len(ts))
            temperature = 9 + 4 * np.sin((hours - 9) / 24 * 2 * np.pi) + rng.normal(0, 0.3, len(ts))
            rows.append(pd.DataFrame({"sensor_id": sensor, "field_id": f.field_id, "ts": ts,
                                      "moisture": moisture.round(2), "temperature": temperature.round(2)}))
    df = pd.concat(rows, ignore_index=True)
    n = len(df)
    spikes = rng.choice(n, int(n * 0.005), replace=False)
    df.loc[spikes, "moisture"] += rng.uniform(10, 40, len(spikes)).round(2)
    broken = rng.choice(n, int(n * 0.001), replace=False)
    df.loc[broken, "temperature"] = 999.0
    missing = rng.choice(n, int(n * 0.003), replace=False)
    df.loc[missing, "moisture"] = np.nan
    dups = df.sample(frac=0.002, random_state=1)
    return pd.concat([df, dups], ignore_index=True)


def make_milk(rng, days, cows=600, start="2026-10-01"):
    dates = pd.date_range(start, periods=days, freq="D")
    idx = pd.MultiIndex.from_product([dates, [f"C{i + 1:03d}" for i in range(cows)], [1, 2]],
                                     names=["date", "cow_id", "milking"])
    df = idx.to_frame(index=False)
    df["milk_kg"] = rng.normal(12, 2.5, len(df)).clip(3).round(1)
    df["date"] = df["date"].dt.date
    return df


def generate(days=7, seed=42):
    rng = np.random.default_rng(seed)
    INCOMING.mkdir(parents=True, exist_ok=True)
    fields = make_fields(rng)
    fields.to_csv(INCOMING / "fields.csv", index=False)
    make_harvest(rng, fields).to_csv(INCOMING / "harvest.csv", index=False)
    make_soil(rng, fields, days).to_csv(INCOMING / "soil_readings.csv", index=False)
    make_milk(rng, days).to_csv(INCOMING / "milk.csv", index=False)


if __name__ == "__main__":
    generate()
