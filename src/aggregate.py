import pandas as pd

from config import MART


def soil_daily(soil):
    return (soil.groupby(["field_id", "date"], as_index=False)
                .agg(moisture=("moisture", "mean"), temperature=("temperature", "mean"),
                     readings=("moisture", "size"))
                .round({"moisture": 2, "temperature": 2}))


def weighted_yield(harvest):
    h = harvest.assign(gross=harvest["yield_c_ha"] * harvest["area_ha"])
    res = h.groupby("crop", as_index=False).agg(area_ha=("area_ha", "sum"), gross_c=("gross", "sum"),
                                                simple_mean=("yield_c_ha", "mean"), fields=("field_id", "size"))
    res["weighted_yield"] = (res["gross_c"] / res["area_ha"]).round(1)
    res["gross_t"] = (res["gross_c"] / 10).round(1)
    res["simple_mean"] = res["simple_mean"].round(1)
    return res[["crop", "fields", "area_ha", "weighted_yield", "simple_mean", "gross_t"]]


def milk_daily(milk):
    res = milk.groupby("date", as_index=False).agg(total_kg=("milk_kg", "sum"), cows=("cow_id", "nunique"))
    res["per_cow_kg"] = (res["total_kg"] / res["cows"]).round(2)
    res["total_kg"] = res["total_kg"].round(1)
    return res


def save_mart(tables):
    MART.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df.to_parquet(MART / f"{name}.parquet", index=False)
