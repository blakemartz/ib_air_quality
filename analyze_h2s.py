#!/usr/bin/env python3
"""
IB Civic Center H2S Analysis
Analyzes hydrogen sulfide trends, spike frequency, and time-of-day patterns.
"""

import pandas as pd
import numpy as np
from datetime import datetime

# SDAPCD H2S threshold levels (ppb) based on their community guidance
THRESHOLDS = {
    "green":  (0, 10),       # Normal / no concern
    "yellow": (10, 30),      # Noticeable odor, sensitive groups take caution
    "orange": (30, 100),     # SDAPCD alert threshold, limit outdoor activity
    "red":    (100, 500),    # Significant health concern, stay indoors
    "purple": (500, float("inf")),  # Extreme / emergency
}

def load_data():
    df1 = pd.read_csv("data/h2s_all.csv", low_memory=False)
    df2 = pd.read_csv("data/apcd_h2s_latest.csv", low_memory=False)
    common = [c for c in df1.columns if c in df2.columns]
    df = pd.concat([df1[common], df2[common]], ignore_index=True)
    df = df.drop_duplicates(subset=["Site Name", "Date with time"])
    df = df.rename(columns={"Date with time": "datetime", "Result": "h2s_ppb", "Site Name": "site"})
    df = df[["site", "datetime", "h2s_ppb", "level", "Latitude", "Longitude"]].copy()
    # Parse mixed-timezone datetimes and convert to Pacific local time
    df["datetime"] = pd.to_datetime(df["datetime"], utc=True).dt.tz_convert("America/Los_Angeles")
    df = df.dropna(subset=["h2s_ppb"])
    df["year"] = df["datetime"].dt.year
    df["month"] = df["datetime"].dt.month
    df["hour"] = df["datetime"].dt.hour
    df["date"] = df["datetime"].dt.date
    df["day_of_week"] = df["datetime"].dt.day_name()
    return df


def print_section(title):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def overview(df):
    print_section("DATASET OVERVIEW")
    print(f"Date range: {df['datetime'].min()} to {df['datetime'].max()}")
    print(f"Total hourly readings: {len(df):,}")
    print(f"\nReadings per station:")
    for site, count in df["site"].value_counts().items():
        site_df = df[df["site"] == site]
        print(f"  {site}: {count:,} readings ({site_df['datetime'].min().date()} to {site_df['datetime'].max().date()})")


def yearly_summary(df):
    print_section("IB CIVIC CENTER — YEARLY SUMMARY")
    for year in sorted(df["year"].unique()):
        ydf = df[df["year"] == year]
        days_with_data = ydf["date"].nunique()
        print(f"\n--- {year} ({days_with_data} days of data) ---")
        print(f"  Mean H2S:   {ydf['h2s_ppb'].mean():.1f} ppb")
        print(f"  Median:     {ydf['h2s_ppb'].median():.1f} ppb")
        print(f"  Max:        {ydf['h2s_ppb'].max():.1f} ppb  (on {ydf.loc[ydf['h2s_ppb'].idxmax(), 'datetime']})")
        print(f"  Std Dev:    {ydf['h2s_ppb'].std():.1f} ppb")
        print(f"  % readings > 0 ppb: {(ydf['h2s_ppb'] > 0).mean()*100:.1f}%")


def spike_days_by_year(df):
    print_section("IB CIVIC CENTER — DAYS WITH SPIKES BY THRESHOLD LEVEL")
    print("(A 'spike day' = at least one hourly reading at or above the threshold)\n")

    thresholds_ppb = [5, 10, 20, 30, 50, 100, 200]
    header = f"{'Year':<8}{'Days w/ data':<14}" + "".join(f"{'≥'+str(t)+'ppb':<10}" for t in thresholds_ppb)
    print(header)
    print("-" * len(header))

    for year in sorted(df["year"].unique()):
        ydf = df[df["year"] == year]
        total_days = ydf["date"].nunique()
        row = f"{year:<8}{total_days:<14}"
        for t in thresholds_ppb:
            spike_days = ydf[ydf["h2s_ppb"] >= t].groupby("date").ngroups
            pct = spike_days / total_days * 100 if total_days > 0 else 0
            row += f"{spike_days:>3} ({pct:>4.0f}%) "
            # row += f"{spike_days:<10}"
        print(row)

    print(f"\n  Color thresholds: Green <10 | Yellow 10-30 | Orange 30-100 | Red 100-500 | Purple 500+")


def time_of_day_analysis(df):
    print_section("IB CIVIC CENTER — TIME OF DAY PATTERNS")
    print("Average H2S (ppb) by hour of day, and % of readings above thresholds\n")

    hourly = df.groupby("hour").agg(
        mean_h2s=("h2s_ppb", "mean"),
        median_h2s=("h2s_ppb", "median"),
        max_h2s=("h2s_ppb", "max"),
        p95_h2s=("h2s_ppb", lambda x: np.nanpercentile(x, 95)),
        count=("h2s_ppb", "count"),
        pct_above_10=("h2s_ppb", lambda x: (x >= 10).mean() * 100),
        pct_above_30=("h2s_ppb", lambda x: (x >= 30).mean() * 100),
    ).reset_index()

    header = f"{'Hour':<7}{'Mean':>7}{'Median':>8}{'P95':>7}{'Max':>7}{'>=10ppb%':>10}{'>=30ppb%':>10}  {'Bar'}"
    print(header)
    print("-" * 80)
    max_mean = hourly["mean_h2s"].max()
    for _, row in hourly.iterrows():
        hr = int(row["hour"])
        time_label = f"{hr:02d}:00"
        bar_len = int(row["mean_h2s"] / max(max_mean, 1) * 30) if max_mean > 0 else 0
        bar = "█" * bar_len
        print(f"{time_label:<7}{row['mean_h2s']:>7.1f}{row['median_h2s']:>8.1f}{row['p95_h2s']:>7.1f}{row['max_h2s']:>7.1f}{row['pct_above_10']:>9.1f}%{row['pct_above_30']:>9.1f}%  {bar}")


def monthly_trend(df):
    print_section("IB CIVIC CENTER — MONTHLY TRENDS")
    print("Average H2S and spike days (>=30ppb) by month\n")

    monthly = []
    for (year, month), mdf in df.groupby(["year", "month"]):
        spike_days = mdf[mdf["h2s_ppb"] >= 30].groupby("date").ngroups
        total_days = mdf["date"].nunique()
        monthly.append({
            "year": year, "month": month,
            "mean": mdf["h2s_ppb"].mean(),
            "max": mdf["h2s_ppb"].max(),
            "spike_days_30": spike_days,
            "total_days": total_days,
        })

    mdf = pd.DataFrame(monthly)
    header = f"{'Month':<12}{'Mean':>7}{'Max':>7}{'Spike days (>=30ppb)':>22}{'Total days':>12}"
    print(header)
    print("-" * 62)
    for _, row in mdf.iterrows():
        label = f"{int(row['year'])}-{int(row['month']):02d}"
        print(f"{label:<12}{row['mean']:>7.1f}{row['max']:>7.1f}{int(row['spike_days_30']):>12} / {int(row['total_days']):<10}")


def day_of_week_analysis(df):
    print_section("IB CIVIC CENTER — DAY OF WEEK PATTERNS")

    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow = df.groupby("day_of_week").agg(
        mean_h2s=("h2s_ppb", "mean"),
        max_h2s=("h2s_ppb", "max"),
        pct_above_30=("h2s_ppb", lambda x: (x >= 30).mean() * 100),
    ).reindex(dow_order)

    print(f"{'Day':<12}{'Mean':>7}{'Max':>7}{'% >=30ppb':>12}")
    print("-" * 40)
    for day, row in dow.iterrows():
        print(f"{day:<12}{row['mean_h2s']:>7.1f}{row['max_h2s']:>7.1f}{row['pct_above_30']:>11.2f}%")


def worst_days(df, n=20):
    print_section(f"IB CIVIC CENTER — TOP {n} WORST DAYS (by max hourly reading)")

    # Find peak hour per day
    idx_max = df.groupby("date")["h2s_ppb"].idxmax()
    peak_hours = df.loc[idx_max].set_index("date")["hour"]

    daily_max = df.groupby("date").agg(
        max_h2s=("h2s_ppb", "max"),
        mean_h2s=("h2s_ppb", "mean"),
        hours_above_30=("h2s_ppb", lambda x: (x >= 30).sum()),
    )
    daily_max["peak_hour"] = peak_hours
    daily_max = daily_max.sort_values("max_h2s", ascending=False).head(n)

    print(f"{'Date':<14}{'Max ppb':>9}{'Mean ppb':>10}{'Hrs >=30':>10}{'Peak Hour':>11}")
    print("-" * 55)
    for date, row in daily_max.iterrows():
        print(f"{str(date):<14}{row['max_h2s']:>9.1f}{row['mean_h2s']:>10.1f}{int(row['hours_above_30']):>10}{int(row['peak_hour']):>8}:00")


def overnight_vs_daytime(df):
    print_section("IB CIVIC CENTER — OVERNIGHT vs DAYTIME")
    print("Overnight = 8PM-8AM, Daytime = 8AM-8PM\n")

    df_copy = df.copy()
    df_copy["period"] = df_copy["hour"].apply(lambda h: "Overnight (8PM-8AM)" if h >= 20 or h < 8 else "Daytime (8AM-8PM)")

    for period, pdf in df_copy.groupby("period"):
        print(f"  {period}:")
        print(f"    Mean:       {pdf['h2s_ppb'].mean():.1f} ppb")
        print(f"    Median:     {pdf['h2s_ppb'].median():.1f} ppb")
        print(f"    P95:        {np.percentile(pdf['h2s_ppb'], 95):.1f} ppb")
        print(f"    Max:        {pdf['h2s_ppb'].max():.1f} ppb")
        print(f"    % >= 10ppb: {(pdf['h2s_ppb'] >= 10).mean()*100:.1f}%")
        print(f"    % >= 30ppb: {(pdf['h2s_ppb'] >= 30).mean()*100:.1f}%")
        print()


def main():
    print("\n" + "█" * 70)
    print("  IMPERIAL BEACH CIVIC CENTER — H2S AIR QUALITY ANALYSIS")
    print("█" * 70)

    df_all = load_data()
    overview(df_all)

    # Filter to IB Civic Center only
    df = df_all[df_all["site"] == "IB CIVIC CTR"].copy()

    if df.empty:
        print("\nERROR: No data found for IB CIVIC CTR")
        print(f"Available sites: {df_all['site'].unique()}")
        return

    print(f"\n  Filtered to IB CIVIC CTR: {len(df):,} hourly readings")

    yearly_summary(df)
    spike_days_by_year(df)
    time_of_day_analysis(df)
    monthly_trend(df)
    day_of_week_analysis(df)
    overnight_vs_daytime(df)
    worst_days(df)


if __name__ == "__main__":
    main()
