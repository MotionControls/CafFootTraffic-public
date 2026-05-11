# Ryan Leacock

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as ticker
import sqlite3
import numpy as np
import os

# Path helpers
BASE = "weather/" if os.path.isdir("weather") else ""

def db(name):
    return sqlite3.connect(BASE + name)

# Shared style across all visualizations
PALETTE = ["#2196F3", "#FF5722", "#4CAF50", "#9C27B0", "#FF9800"]
plt.rcParams.update({
    "figure.facecolor": "#F8F9FA",
    "axes.facecolor":   "#FFFFFF",
    "axes.edgecolor":   "#CCCCCC",
    "axes.grid":        True,
    "grid.color":       "#EEEEEE",
    "grid.linestyle":   "-",
    "axes.spines.top":  False,
    "axes.spines.right":False,
    "font.family":      "DejaVu Sans",
    "font.size":        10,
})

# 1. Daily Temperature Range  (TMAX / TMIN shaded band)
def plot_temperature_range():
    df = pd.read_csv(BASE + "NOAA_Daily.csv", low_memory=False)
    df = df[df["STATION"] == "USC00402009"][["DATE", "TMAX", "TMIN"]].dropna()
    df["DATE"] = pd.to_datetime(df["DATE"])
    df = df.sort_values("DATE")

    fig, ax = plt.subplots(figsize=(14, 5))
    fig.suptitle("Daily Temperature Range — Cookeville, TN (2021–2025)",
                 fontsize=13, fontweight="bold", x=0.5, y=1.01)

    # 7-day rolling smooth for readability
    df["TMAX_s"] = df["TMAX"].rolling(7, center=True).mean()
    df["TMIN_s"] = df["TMIN"].rolling(7, center=True).mean()

    ax.fill_between(df["DATE"], df["TMIN_s"], df["TMAX_s"],
                    alpha=0.25, color="#FF5722", label="Daily range (7-day avg)")
    ax.plot(df["DATE"], df["TMAX_s"], color="#FF5722", lw=1.5, label="TMAX")
    ax.plot(df["DATE"], df["TMIN_s"], color="#2196F3", lw=1.5, label="TMIN")
    ax.axhline(32, color="#2196F3", lw=0.8, linestyle="--", alpha=0.6, label="Freezing (32 °F)")

    ax.set_ylabel("Temperature (°F)")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    plt.xticks(rotation=35, ha="right")
    ax.legend(framealpha=0.8)
    plt.tight_layout()
    plt.savefig(BASE + "vis_1_temperature_range.png", dpi=150, bbox_inches="tight")
    plt.show()
    print("Saved vis_1_temperature_range.png")


# 2. Monthly Precipitation by Year  (grouped bar chart)
def plot_monthly_precipitation():
    df = pd.read_csv(BASE + "NOAA_Daily.csv", low_memory=False)
    df = df[df["STATION"] == "USC00402009"][["DATE", "PRCP"]].dropna()
    df["DATE"] = pd.to_datetime(df["DATE"])
    df["Year"] = df["DATE"].dt.year
    df["Month"] = df["DATE"].dt.month

    monthly = df.groupby(["Year", "Month"])["PRCP"].sum().reset_index()
    years = sorted(monthly["Year"].unique())
    months = range(1, 13)
    month_labels = ["Jan","Feb","Mar","Apr","May","Jun",
                    "Jul","Aug","Sep","Oct","Nov","Dec"]

    fig, ax = plt.subplots(figsize=(14, 5))
    fig.suptitle("Monthly Total Precipitation by Year — Cookeville, TN",
                 fontsize=13, fontweight="bold")

    n = len(years)
    width = 0.8 / n
    x = np.arange(12)

    for i, (year, color) in enumerate(zip(years, PALETTE)):
        vals = [monthly[(monthly["Year"]==year) & (monthly["Month"]==m)]["PRCP"].sum()
                for m in months]
        ax.bar(x + i*width - (n-1)*width/2, vals, width*0.9,
               label=str(year), color=color, alpha=0.85)

    ax.set_xticks(x)
    ax.set_xticklabels(month_labels)
    ax.set_ylabel("Total Precipitation (inches)")
    ax.legend(title="Year", framealpha=0.8)
    plt.tight_layout()
    plt.savefig(BASE + "vis_2_monthly_precip.png", dpi=150, bbox_inches="tight")
    plt.show()
    print("Saved vis_2_monthly_precip.png")


# 3. Hourly Temperature Heatmap  (month × hour-of-day)
def plot_hourly_temp_heatmap():
    con = db("NOAA_Data.sqlite")
    df = pd.read_sql("SELECT Date, Temperature FROM NOAA_Weather WHERE Temperature IS NOT NULL", con)
    con.close()

    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"] = df["Date"].dt.month
    df["Hour"] = df["Date"].dt.hour
    df["Temp_C"] = df["Temperature"]    # already in °C (tenths were divided)
    df["Temp_F"] = df["Temp_C"] * 9/5 + 32  # convert to °F

    pivot = df.groupby(["Month","Hour"])["Temp_F"].mean().unstack(level=1)

    month_labels = ["Jan","Feb","Mar","Apr","May","Jun",
                    "Jul","Aug","Sep","Oct","Nov","Dec"]

    fig, ax = plt.subplots(figsize=(14, 5))
    fig.suptitle("Average Hourly Temperature by Month — Cookeville, TN (2021-2025)",
                 fontsize=13, fontweight="bold")

    im = ax.imshow(pivot.values, aspect="auto", cmap="RdYlBu_r",
                   interpolation="nearest")
    cbar = plt.colorbar(im, ax=ax, pad=0.02)
    cbar.set_label("Avg Temperature (°F)")

    ax.set_yticks(range(12))
    ax.set_yticklabels(month_labels)
    ax.set_xticks(range(0, 24, 2))
    ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 2)], rotation=35, ha="right")
    ax.set_xlabel("Hour of Day (UTC)")
    ax.grid(False)
    plt.tight_layout()
    plt.savefig(BASE + "vis_3_hourly_heatmap.png", dpi=150, bbox_inches="tight")
    plt.show()
    print("Saved vis_3_hourly_heatmap.png")


# 4. Weather Event Frequency  (bar chart from Unstacked_Weather)
def plot_weather_events():
    con = db("NOAA_Data.sqlite")
    counts = pd.read_sql(
        "SELECT Type, COUNT(*) AS Count FROM Unstacked_Weather GROUP BY Type ORDER BY Count DESC",
        con)
    con.close()
    counts = counts[counts["Type"].notna()]

    fig, ax = plt.subplots(figsize=(10, 5))
    fig.suptitle("Weather Event Frequency — Cookeville, TN (2021–2025)",
                 fontsize=13, fontweight="bold")

    colors = plt.cm.tab10(np.linspace(0, 1, len(counts)))
    bars = ax.barh(counts["Type"], counts["Count"], color=colors, edgecolor="white")

    for bar, val in zip(bars, counts["Count"]):
        ax.text(bar.get_width() + 8, bar.get_y() + bar.get_height()/2,
                str(val), va="center", fontsize=9)

    ax.set_xlabel("Number of Hourly Observations")
    ax.invert_yaxis()
    ax.set_xlim(0, counts["Count"].max() * 1.12)
    ax.grid(axis="y", visible=False)
    plt.tight_layout()
    plt.savefig(BASE + "vis_4_weather_events.png", dpi=150, bbox_inches="tight")
    plt.show()
    print("Saved vis_4_weather_events.png")


# 5. Cumulative Annual Precipitation  (improved generalvisual.py)
def plot_cumulative_precip():
    df = pd.read_csv(BASE + "NOAA_Daily.csv", low_memory=False)
    df = df[df["STATION"] == "USC00402009"][["DATE", "PRCP"]].fillna(0)
    df["DATE"] = pd.to_datetime(df["DATE"])
    df["Year"] = df["DATE"].dt.year
    df["DOY"] = df["DATE"].dt.dayofyear

    fig, ax = plt.subplots(figsize=(12, 5))
    fig.suptitle("Cumulative Annual Precipitation — Cookeville, TN",
                 fontsize=13, fontweight="bold")

    for year, color in zip(sorted(df["Year"].unique()), PALETTE):
        sub = df[df["Year"] == year].sort_values("DOY")
        cumm = sub["PRCP"].cumsum()
        lw = 2.5 if year == df["Year"].max() else 1.5
        ax.plot(sub["DOY"], cumm, label=str(year), color=color, lw=lw)

    ax.set_xlabel("Day of Year")
    ax.set_ylabel("Cumulative Precipitation (inches)")
    ax.xaxis.set_major_locator(ticker.MultipleLocator(30))
    ax.legend(title="Year", framealpha=0.8)
    plt.tight_layout()
    plt.savefig(BASE + "vis_5_cumulative_precip.png", dpi=150, bbox_inches="tight")
    plt.show()
    print("Saved vis_5_cumulative_precip.png")


# 6. NWS Recent Conditions  (last ~7 days: temp + humidity + wind)
def plot_nws_recent():
    con = db("NWS.sqlite")
    df = pd.read_sql("SELECT * FROM NWS_Climate ORDER BY timestamp ASC", con)
    con.close()

    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["temperature_F"] = df["temperature"] * 9/5 + 32    # °C → °F
    df["windSpeed_mph"] = df["windSpeed"] * 0.621371    # km/h → mph
    df["windGust_mph"] = df["windGust"] * 0.621371

    fig, axes = plt.subplots(3, 1, figsize=(13, 9), sharex=True)
    fig.suptitle("NWS Recent Conditions — Cookeville, TN (KSRB)",
                 fontsize=13, fontweight="bold")

    # Temperature
    axes[0].plot(df["timestamp"], df["temperature_F"], color="#FF5722", lw=1.5)
    axes[0].axhline(32, color="#2196F3", lw=0.8, linestyle="--", alpha=0.7, label="32 °F")
    axes[0].set_ylabel("Temperature (°F)")
    axes[0].legend(fontsize=8)

    # Relative Humidity
    axes[1].fill_between(df["timestamp"], df["relativeHumidity"],
                         alpha=0.4, color="#4CAF50")
    axes[1].plot(df["timestamp"], df["relativeHumidity"], color="#4CAF50", lw=1.5)
    axes[1].set_ylabel("Rel. Humidity (%)")
    axes[1].set_ylim(0, 105)

    # Wind Speed + Gusts
    axes[2].plot(df["timestamp"], df["windSpeed_mph"], color="#9C27B0", lw=1.5,
                 label="Wind Speed")
    axes[2].scatter(df["timestamp"], df["windGust_mph"], color="#FF9800", s=12,
                    zorder=3, label="Gusts", alpha=0.7)
    axes[2].set_ylabel("Wind (mph)")
    axes[2].legend(fontsize=8)

    for ax in axes:
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        plt.setp(ax.get_xticklabels(), rotation=25, ha="right")

    plt.tight_layout()
    plt.savefig(BASE + "vis_6_nws_recent.png", dpi=150, bbox_inches="tight")
    plt.show()
    print("Saved vis_6_nws_recent.png")


# Run all
if __name__ == "__main__":
    print("Generating weather visualizations...\n")
    plot_temperature_range()
    plot_monthly_precipitation()
    plot_hourly_temp_heatmap()
    plot_weather_events()
    plot_cumulative_precip()
    plot_nws_recent()
    print("\nAll done!")
