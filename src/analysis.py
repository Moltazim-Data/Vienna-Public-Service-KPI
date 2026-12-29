"""Service KPIs (SLA, FCR, CSAT), district comparison, weekly forecast, Power BI star schema export."""
import json, numpy as np, pandas as pd
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "outputs"; OUT.mkdir(exist_ok=True)
df = pd.read_csv(ROOT / "data" / "service_requests.csv", parse_dates=["date"])
df["sla_met"] = df.resolution_hours <= df.sla_target_hours
R = {"requests": len(df), "sla_met_pct": round(df.sla_met.mean() * 100, 1),
     "fcr_pct": round(df.first_contact_resolution.mean() * 100, 1), "csat_avg": round(df.satisfaction_1_5.mean(), 2),
     "median_resolution_h": round(df.resolution_hours.median(), 1)}
R["requests_2026_vs_2025_same_period_pct"] = round((df[df.date.dt.year == 2026].shape[0] / df[(df.date.dt.year == 2025) & (df.date.dt.month <= 11)].shape[0] - 1) * 100, 1)
cat = df.groupby("category").agg(requests=("request_id", "size"), sla_met_pct=("sla_met", "mean"), csat=("satisfaction_1_5", "mean"))
cat["sla_met_pct"] = (cat.sla_met_pct * 100).round(1); cat["csat"] = cat.csat.round(2); R["by_category"] = cat.sort_values("sla_met_pct").reset_index().to_dict("records")
ch = df.groupby("channel").agg(share=("request_id", "size"), fcr=("first_contact_resolution", "mean"), hours=("resolution_hours", "median"))
ch["share"] = (ch.share / ch.share.sum() * 100).round(1); ch["fcr"] = (ch.fcr * 100).round(1); R["by_channel"] = ch.reset_index().to_dict("records")
dis = df.groupby("district").agg(requests=("request_id", "size"), sla=("sla_met", "mean"), csat=("satisfaction_1_5", "mean"))
dis["sla"] = (dis.sla * 100).round(1); R["worst_districts_sla"] = dis.sort_values("sla").head(3).reset_index()[["district", "sla"]].to_dict("records")
# heating repairs in winter
heat = df[df.category == "Repair – heating"]
R["heating_sla_winter_pct"] = round(heat[heat.date.dt.month.isin([12, 1, 2])].sla_met.mean() * 100, 1)
R["heating_sla_other_pct"] = round(heat[~heat.date.dt.month.isin([12, 1, 2])].sla_met.mean() * 100, 1)
# weekly forecast: seasonal naive (same week last year) scaled by YoY trend of last 8 weeks
wk = df.set_index("date").resample("W-MON", label="left", closed="left").request_id.count()
wk = wk.iloc[1:-1]
trend = wk.iloc[-8:].sum() / wk.shift(52).iloc[-8:].sum()
fc_idx = pd.date_range(wk.index[-1] + pd.Timedelta(weeks=1), periods=8, freq="W-MON")
fc = pd.Series([wk.get(d - pd.Timedelta(weeks=52), np.nan) for d in fc_idx], index=fc_idx) * trend
# backtest the method on the last 8 actual weeks
bt = wk.shift(52).iloc[-8:] * (wk.iloc[-16:-8].sum() / wk.shift(52).iloc[-16:-8].sum())
R["forecast_mape_pct"] = round(float((abs(bt - wk.iloc[-8:]) / wk.iloc[-8:]).mean() * 100), 1)
R["forecast_next8_weeks"] = {d.strftime("%Y-%m-%d"): int(v) for d, v in fc.items()}
# Power BI star schema
fact = df[["request_id", "date", "district", "category", "channel", "resolution_hours", "sla_target_hours", "sla_met", "first_contact_resolution", "satisfaction_1_5"]]
(OUT / "powerbi_model" / "README.txt").write_text("fact_requests = data/service_requests.csv (load it as the fact table) + sla_met = resolution_hours <= sla_target_hours\n", encoding="utf-8")
pd.DataFrame({"date": pd.date_range(df.date.min(), df.date.max())}).assign(year=lambda x: x.date.dt.year, month=lambda x: x.date.dt.month,
    week=lambda x: x.date.dt.isocalendar().week.astype(int), weekday=lambda x: x.date.dt.day_name()).to_csv(OUT / "powerbi_model" / "dim_date.csv", index=False)
pd.DataFrame({"district": range(1, 24), "district_name": [f"{i}. Bezirk" for i in range(1, 24)]}).to_csv(OUT / "powerbi_model" / "dim_district.csv", index=False)
(OUT / "powerbi_model" / "measures.dax").write_text(
    "Requests = COUNTROWS(fact_requests)\n"
    "SLA met % = DIVIDE(CALCULATE(COUNTROWS(fact_requests), fact_requests[sla_met] = TRUE()), [Requests])\n"
    "FCR % = DIVIDE(CALCULATE(COUNTROWS(fact_requests), fact_requests[first_contact_resolution] = TRUE()), [Requests])\n"
    "CSAT = AVERAGE(fact_requests[satisfaction_1_5])\n"
    "Requests YoY % = VAR PY = CALCULATE([Requests], SAMEPERIODLASTYEAR(dim_date[date])) RETURN DIVIDE([Requests] - PY, PY)\n", encoding="utf-8")
# charts
fig, ax = plt.subplots(figsize=(9, 4)); wk.plot(ax=ax, color="#2b6cb0", label="Actual"); fc.plot(ax=ax, color="#dd6b20", ls="--", label="Forecast (8 weeks)")
ax.set_ylabel("Requests per week"); ax.set_xlabel(""); ax.legend(); ax.set_title("Weekly service requests – winter peaks and forecast")
fig.tight_layout(); fig.savefig(OUT / "weekly_requests_forecast.png", dpi=150); plt.close(fig)
c = cat.sort_values("sla_met_pct")
fig, ax = plt.subplots(figsize=(7, 4)); ax.barh(c.index, c.sla_met_pct, color=np.where(c.sla_met_pct < 85, "#c53030", "#2f855a"))
ax.axvline(85, ls="--", color="grey"); ax.set_xlabel("SLA met (%) – target 85%"); ax.set_title("SLA compliance by category")
fig.tight_layout(); fig.savefig(OUT / "sla_by_category.png", dpi=150); plt.close(fig)
fig, ax = plt.subplots(figsize=(8, 4)); ax.bar(dis.index.astype(str), dis.sla, color="#4a5568"); ax.axhline(R["sla_met_pct"], ls="--", color="#dd6b20")
ax.set_ylim(dis.sla.min() - 3, dis.sla.max() + 2); ax.set_xlabel("District (Bezirk)"); ax.set_ylabel("SLA met (%)"); ax.set_title("SLA by district (dashed = city average)")
fig.tight_layout(); fig.savefig(OUT / "sla_by_district.png", dpi=150); plt.close(fig)
json.dump(R, open(OUT / "results.json", "w"), indent=2, ensure_ascii=False); print(json.dumps({k: v for k, v in R.items() if k not in ("forecast_next8_weeks",)}, indent=1, ensure_ascii=False))
