# Imperial Beach Air Quality Monitor

Tracking hydrogen sulfide (H2S) exposure in Imperial Beach, SD from the Tijuana River Valley sewage crisis.

Uses public data from SDAPCD monitors via UCSD Resilient Shield — no API keys needed.

## Quick Start

```bash
# Download data
mkdir -p data
curl -o data/h2s_all.csv "https://oss.resilientservice.mooo.com/resilentpublic/tijuana/sd_apcd_air/output/h2s_all/h2s_all.csv"
curl -o data/apcd_h2s_latest.csv "https://oss.resilientservice.mooo.com/resilentpublic/tijuana/sd_apcd_air/output/apcd_h2s_latest.csv"

# Run analysis
python3 analyze_h2s.py
```

Requires Python 3, pandas, numpy.

## Using with Claude Code

This repo includes a `CLAUDE.md` with full documentation of data sources, schemas, API endpoints, and station metadata. Open the repo in [Claude Code](https://claude.ai/claude-code) and ask it anything — it has all the context it needs to pull data, run analysis, or build new features.

```bash
cd ib_air_quality
claude
```

## What's Here

- `analyze_h2s.py` — H2S trend analysis for IB Civic Center: yearly summaries, spike frequency, time-of-day patterns, worst days
- `CLAUDE.md` — Complete reference for all data sources, schemas, and station info
- `data/` — Downloaded CSVs (gitignored, re-downloadable)

## Data Source

All H2S data comes from SDAPCD Teledyne T101 monitors at three stations near the Tijuana River Valley. The data is hosted in a public S3 bucket by UCSD Resilient Shield at:

```
https://oss.resilientservice.mooo.com/resilentpublic/tijuana/sd_apcd_air/
```

Hourly readings, daily raw files back to Jan 2023, and rolling/yearly aggregations are all freely available. See `CLAUDE.md` for the full file inventory.
