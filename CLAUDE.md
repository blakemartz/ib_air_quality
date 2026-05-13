# IB Air Quality

Monitoring and analyzing air quality in Imperial Beach, SD — focused on hydrogen sulfide (H2S) from the Tijuana River Valley sewage crisis. This is a personal health project; the priority station is **IB Civic Center** (32.576139, -117.115361).

## Data Sources

All data originates from SDAPCD Teledyne T101 monitors. The primary access point is a public S3 bucket maintained by UCSD Resilient Shield — no API keys needed.

### S3 Bucket (primary)
Base: `https://oss.resilientservice.mooo.com/resilentpublic/tijuana/sd_apcd_air/`

| Path | What | Update frequency |
|------|------|-----------------|
| `output/h2s_all/h2s_all.csv` | All H2S, all stations, all years | Periodic rebuild |
| `output/apcd_h2s_latest.csv` | Recent months H2S | Daily |
| `output/hs2_lastday.records.json` | Last ~56hrs, JSON w/ level colors | Hourly |
| `output/hs2_current.records.json` | Current hour only | Hourly |
| `output/h2s_30days.csv` | Rolling 30-day window | Daily |
| `output/yearly/h2s/{year}/apcd_h2s_{year}.csv` | Yearly H2S archives (2023-2025) | Yearly |
| `output/yearly/all/{year}/apcd_all_{year}.csv` | ALL pollutants yearly (O3,NO2,CO,H2S,PM,SO2,met) | Yearly |
| `raw/{year}/yesterday_YYYYMMDD.CSV` | Raw daily CSVs, all SD stations/pollutants | Daily (since 2023-01-01) |

The bucket supports S3 XML listing: `?prefix=tijuana/sd_apcd_air/output/&delimiter=/`

### Other sources (not yet integrated)
- **PurpleAir** — PM2.5 sensors in IB. API at `develop.purpleair.com`, free key via Google account. Bounding box query: ~32.56-32.60 lat, -117.14 to -117.11 lng.
- **SDAPCD PowerBI dashboard** — `https://app.powerbigov.us/view?r=eyJrIjoiNzU5YzE4NjAtZTZhMS00ZDg3LTkwMzktYzRiMjkzNDY5ZmU2IiwidCI6IjQ1NjNhZjEzLWMwMjktNDFiMy1iNzRjLTk2NWU4ZWVjOGY5NiJ9` (same underlying data, JS-rendered, hard to scrape)
- **EPA AQS API** — `https://aqs.epa.gov/data/api/`, H2S param code 42402, SD County FIPS 06-073. Data delayed 6+ months.
- **AirNow API** — real-time AQI by zip 91932.
- **UCSD Airborne Institute** — `https://airborne.ucsd.edu/h2s/` — 1-min H2S from Leon Ave, Nestor. Also NO, NO2, PM, NH3, SO2.
- **SDAPCD alert signup** — `https://public.govdelivery.com/accounts/CASDCAPCD/subscriber/new`

## H2S Stations

| Site Name | Location | Lat/Lng |
|-----------|----------|---------|
| `IB CIVIC CTR` | Imperial Beach Civic Center | 32.576139, -117.115361 |
| `NESTOR - BES` | Berry Elementary School, Nestor | 32.567097, -117.090656 |
| `SAN YSIDRO` | Fire Station #29, San Ysidro | 32.552794, -117.047286 |

## H2S Threshold Levels (SDAPCD guidance)

- **Green** <10 ppb — no concern
- **Yellow** 10-30 ppb — noticeable odor, sensitive groups take caution
- **Orange** 30-100 ppb — SDAPCD alert level, limit outdoor activity
- **Red** 100-500 ppb — stay indoors
- **Purple** 500+ ppb — emergency

## CSV Schema (h2s_all.csv)
```
SiteName, Latitude, Longitude, AgencyName, geometry, LongName, Parameter,
Site Name, Date with time, Result, Qualifier, Original Value, Icons,
aggregation_year, date_processed, level
```
- `Date with time`: ISO 8601 with tz offset (mixed PST/PDT) — parse with `utc=True` then convert to `America/Los_Angeles`
- `Result`: H2S in ppb (float). NaN rows exist — drop them.
- `level`: green/yellow/orange/red/purple/white(missing)

## Running

```bash
# Download data
mkdir -p data
curl -o data/h2s_all.csv "https://oss.resilientservice.mooo.com/resilentpublic/tijuana/sd_apcd_air/output/h2s_all/h2s_all.csv"
curl -o data/apcd_h2s_latest.csv "https://oss.resilientservice.mooo.com/resilentpublic/tijuana/sd_apcd_air/output/apcd_h2s_latest.csv"

# Run analysis
python3 analyze_h2s.py
```

Requires: Python 3, pandas, numpy.
