import pandas as pd

from config import CLEAN, LIMITS, SIGMA_K


def within_limits(values, column):
    low, high = LIMITS[column]
    return values.between(low, high)


def three_sigma_ok(reference, values, k=SIGMA_K):
    mean = reference.mean()
    sigma = reference.std(ddof=0)
    return (values - mean).abs() <= k * sigma


def clean_soil(df):
    stats = {"исходных записей": len(df)}
    df = df.drop_duplicates(subset=["sensor_id", "ts"])
    stats["после удаления дубликатов"] = len(df)
    df = df.dropna(subset=["moisture", "temperature"])
    stats["после удаления пропусков"] = len(df)
    df = df.assign(ts=pd.to_datetime(df["ts"]))
    df = df.assign(date=df["ts"].dt.date)

    anomalies = []
    limits_ok = within_limits(df["moisture"], "moisture") & within_limits(df["temperature"], "temperature")
    anomalies.append(df[~limits_ok].assign(reason="вне допустимых пределов"))
    df = df[limits_ok]

    kept = []
    for _, sensor in df.sort_values("ts").groupby("sensor_id"):
        reference = None
        for _, day in sensor.groupby("date"):
            ref = day if reference is None else reference
            ok = three_sigma_ok(ref["moisture"], day["moisture"]) & \
                three_sigma_ok(ref["temperature"], day["temperature"])
            anomalies.append(day[~ok].assign(reason="правило трёх сигм"))
            kept.append(day[ok])
            if ok.any():
                reference = day[ok]
    clean = pd.concat(kept, ignore_index=True)
    stats["после отсева аномалий"] = len(clean)
    return clean, pd.concat(anomalies, ignore_index=True), stats


def clean_milk(df):
    df = df.drop_duplicates(subset=["date", "cow_id", "milking"]).dropna(subset=["milk_kg"])
    return df[within_limits(df["milk_kg"], "milk_kg")]


def clean_harvest(df, fields):
    df = df.dropna().merge(fields, on="field_id", how="inner")
    return df[df["yield_c_ha"] > 0]


def save_clean(tables):
    CLEAN.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df.to_parquet(CLEAN / f"{name}.parquet", index=False)
