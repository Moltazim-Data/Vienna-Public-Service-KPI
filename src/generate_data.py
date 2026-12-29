"""Synthetic service-request data for a FICTIONAL municipal housing service in Vienna (23 districts), 2025–2026."""
import numpy as np, pandas as pd
from pathlib import Path
rng = np.random.default_rng(23)
days = pd.date_range("2025-01-01", "2026-11-30", freq="D")
districts = list(range(1, 24))
size = np.array([1, 2, 2, 2, 3, 2, 2, 1, 2, 9, 5, 5, 3, 4, 4, 5, 3, 3, 3, 6, 9, 10, 5], float); size /= size.sum()
cats = ["Repair – heating", "Repair – water", "Repair – lift", "Noise complaint", "Rent & billing", "Cleaning", "Other"]
cat_p = [.17, .16, .07, .14, .22, .14, .10]
rows = []; rid = 1
for d in days:
    winter = 1.35 if d.month in (12, 1, 2) else 1.0
    n = rng.poisson(90 * winter * (0.55 if d.dayofweek >= 5 else 1.0) * (1 + 0.06 * (d.year - 2025)))
    cat = rng.choice(cats, n, p=cat_p)
    heat = (cat == "Repair – heating")
    channel = rng.choice(["Phone", "Online portal", "App", "Email", "In person"], n, p=[.42, .26, .14, .12, .06])
    target_h = np.select([np.char.startswith(cat.astype(str), "Repair"), cat == "Rent & billing"], [72, 120], 96)
    hours = rng.gamma(2.0, 22, n) * np.where(heat & (winter > 1), 1.5, 1) * np.where(channel == "Online portal", 0.85, 1)
    for i in range(n):
        rows.append((rid, d.strftime("%Y-%m-%d"), int(rng.choice(districts, p=size)), cat[i], channel[i],
                     round(float(hours[i]), 1), int(target_h[i]), bool(rng.random() < (0.74 if channel[i] == "Phone" else 0.63)),
                     int(np.clip(rng.normal(4.1 if hours[i] < target_h[i] else 3.2, 0.7), 1, 5))))
        rid += 1
df = pd.DataFrame(rows, columns=["request_id", "date", "district", "category", "channel", "resolution_hours",
                                 "sla_target_hours", "first_contact_resolution", "satisfaction_1_5"])
(Path(__file__).resolve().parents[1] / "data").mkdir(exist_ok=True)
df.to_csv(Path(__file__).resolve().parents[1] / "data" / "service_requests.csv", index=False); print(len(df))
