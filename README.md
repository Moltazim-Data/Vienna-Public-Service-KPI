<h1 align="center">Vienna Public Service KPIs</h1>
<p align="center"><b>SLA · First-contact resolution · CSAT · Forecast · Power BI model</b></p>
<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=white" />
  <img src="https://img.shields.io/badge/DAX-F2C811?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Forecasting-dd6b20?style=for-the-badge" />
</p>

Service-performance analysis for a **fictional** municipal housing service in Vienna's 23 districts:
SLA compliance, first-contact resolution (FCR), satisfaction, channel mix, district comparison,
a weekly **volume forecast** and a ready-to-use **Power BI star schema with DAX measures**.

> [!NOTE]
> **Data:** synthetic (60,432 requests, Jan 2025 – Nov 2026) generated with `src/generate_data.py`. Fictional organisation – not real data from any public body.

## 📊 Results

| KPI | Value |
|---|---|
| Requests | 60,432 (2026 vs 2025: +6.1%) |
| **SLA met** | **90.5%** |
| First-contact resolution | 67.7% |
| Satisfaction (1–5) | 3.51 |
| Median resolution time | 35.9 h |
| **Heating repairs – SLA in winter** | **67.8%** (rest of year 85.3%) ❌ |
| Forecast accuracy (backtest MAPE, 8 weeks) | 4.4% |

| Category | Requests | SLA met | CSAT |
|---|---|---|---|
| Repair – heating | 10,383 | 80.7% | 3.43 |
| Repair – water | 9,497 | 85.0% | 3.46 |
| Repair – lift | 4,041 | 85.4% | 3.46 |
| Noise complaint | 8,397 | 93.6% | 3.53 |
| Other | 6,157 | 93.6% | 3.55 |
| Cleaning | 8,478 | 94.1% | 3.54 |
| Rent & billing | 13,479 | 97.8% | 3.57 |

| Channel | Share | FCR | Median time |
|---|---|---|---|
| Phone | 41.9% | 74.0% | 37.5 h |
| Online portal | 25.9% | 63.3% | 31.8 h |
| App | 14.1% | 63.3% | 37.6 h |
| Email | 11.9% | 63.2% | 37.7 h |
| In person | 6.2% | 62.5% | 36.9 h |

![Weekly requests and forecast](outputs/weekly_requests_forecast.png)
![SLA by category](outputs/sla_by_category.png)
![SLA by district](outputs/sla_by_district.png)

## 💡 Recommendations
- ❌ **Winter heating repairs** are the weak spot (67.8% SLA) → add technician capacity Dec–Feb; the forecast shows the peak weeks in advance.
- 📞 **Phone has the best FCR**, the **online portal the fastest resolution** → route simple billing questions online, keep phone for complex cases.
- 📈 Volume is growing 6.1% a year → plan staffing with the weekly forecast.
- 🗺 District differences are small → the issue is the category (heating), not the location.

## Power BI model
`outputs/powerbi_model/`
- Fact: `data/service_requests.csv` · Dimensions: `dim_date.csv`, `dim_district.csv`
- `measures.dax`: Requests, SLA met %, FCR %, CSAT, Requests YoY % (`SAMEPERIODLASTYEAR`)

## 🔬 Method
- SLA targets per category (repairs 72 h, billing 120 h, others 96 h)
- Forecast = seasonal naive (same week last year) × recent year-over-year trend, backtested on the last 8 weeks

## 🧰 Skills demonstrated
- Service KPIs: SLA, FCR, CSAT
- Channel and district performance
- Weekly demand forecast with backtest (MAPE)
- Star schema + DAX measures for Power BI
- Staffing recommendations from data

## ▶️ Run it
```bash
pip install -r requirements.txt
python src/generate_data.py
python src/analysis.py
```

**Tools:** Python · pandas · Matplotlib · Power BI (star schema, DAX) · service KPIs (SLA, FCR, CSAT) · forecasting

---

<p align="center">Built by <b>Abdelhamid Moltazim</b> · Data & Business Analyst, Vienna<br/><a href="https://moltazimdata.com">moltazimdata.com</a> · <a href="https://www.linkedin.com/in/abdelhamid-moltazim">LinkedIn</a> · <a href="https://github.com/Moltazim-Data">GitHub</a></p>
