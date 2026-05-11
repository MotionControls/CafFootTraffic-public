# Ryan Leacock

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker
from matplotlib.gridspec import GridSpec
from pathlib import Path

# Handle data directory issues
def find_data_dir() -> Path:
    # 1. Same folder as this script
    script_dir = Path(__file__).parent
    if list(script_dir.glob("*_hourly.csv")):
        return script_dir

    # 2. Current working directory
    cwd = Path.cwd()
    if list(cwd.glob("*_hourly.csv")):
        return cwd

    # Some extra validation provided by Claude
    # 3. Folder-picker dialog (Windows/Mac/Linux with a desktop)
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showinfo(
            "Select Data Folder",
            "Please select the folder that contains your *_hourly.csv and *_totals.csv files."
        )
        chosen = filedialog.askdirectory(title="Select folder with CAF CSV files")
        root.destroy()
        if chosen:
            return Path(chosen)
    except Exception:
        pass

    # 4. Ask on the command line
    print("\nCould not find *_hourly.csv files automatically.")
    path_str = input("Enter the full path to the folder with the CSV files: ").strip()
    return Path(path_str)

# Colors and formatting across all charts
YEARS   = [2021, 2022, 2023, 2024, 2025]
PALETTE = {2021: "#4C72B0", 2022: "#DD8452", 2023: "#55A868",
           2024: "#C44E52", 2025: "#8172B2"}

DAY_ORDER  = ["Monday", "Tuesday", "Wednesday", "Thursday",
              "Friday", "Saturday", "Sunday"]
MONTH_ABBR = ["Jan","Feb","Mar","Apr","May","Jun",
              "Jul","Aug","Sep","Oct","Nov","Dec"]

# Load and clean data
def load_data(data_dir: Path):
    hourly_frames, totals_frames = [], []

    for fp in sorted(data_dir.glob("*_hourly.csv")):
        df = pd.read_csv(fp, index_col=0)
        df["Datetime"] = pd.to_datetime(df["Datetime"])
        df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
        hourly_frames.append(df)

    for fp in sorted(data_dir.glob("*_totals.csv")):
        df = pd.read_csv(fp, index_col=0)
        df["Date"]  = pd.to_datetime(df["Date"])
        df["Total"] = pd.to_numeric(df["Total"], errors="coerce")
        totals_frames.append(df)

    hourly = (pd.concat(hourly_frames, ignore_index=True)
                .drop_duplicates(subset=["Datetime"])
                .dropna(subset=["Sales"])
                .sort_values("Datetime")
                .reset_index(drop=True))

    totals = (pd.concat(totals_frames, ignore_index=True)
                .drop_duplicates(subset=["Date"])
                .dropna(subset=["Total"])
                .sort_values("Date")
                .reset_index(drop=True))

    # Derived columns
    hourly["Date"] = hourly["Datetime"].dt.normalize()
    hourly["Year"] = hourly["Datetime"].dt.year
    hourly["Month"] = hourly["Datetime"].dt.month
    hourly["Hour"] = hourly["Datetime"].dt.hour
    hourly["DayOfWeek"] = hourly["Datetime"].dt.day_name()

    totals["Year"] = totals["Date"].dt.year
    totals["Month"] = totals["Date"].dt.month
    totals["DayOfWeek"] = totals["Date"].dt.day_name()
    totals["Week"] = totals["Date"].dt.isocalendar().week.astype(int)

    return hourly, totals

# Plot helpers
def style_ax(ax, title, xlabel=None, ylabel=None):
    ax.set_title(title, fontsize=13, fontweight="bold", pad=10)
    if xlabel: ax.set_xlabel(xlabel, fontsize=9)
    if ylabel: ax.set_ylabel(ylabel, fontsize=9)
    ax.tick_params(labelsize=8)
    ax.spines[["top","right"]].set_visible(False)
    ax.grid(axis="y", linewidth=0.4, alpha=0.5)

# Make all the plots 

def plot_daily_timeseries(ax, totals):
    # Rolling 7-day average of daily patron counts, coloured by year.
    for year, grp in totals.groupby("Year"):
        grp = grp.sort_values("Date").set_index("Date")
        roll = grp["Total"].rolling(7, center=True).mean()
        ax.plot(grp.index, roll, color=PALETTE.get(year, "grey"),
                linewidth=1.8, label=str(year))
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1,4,7,10]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    ax.legend(fontsize=8, framealpha=0.6)
    style_ax(ax, "Daily Patron Count — 7-Day Rolling Average", ylabel="Patrons")
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right")


def plot_monthly_avg(ax, totals):
    # Average monthly patron counts per year.
    monthly = (totals.groupby(["Year","Month"])["Total"].mean().reset_index())
    bar_width = 0.15
    x = np.arange(1, 13)
    for i, year in enumerate(YEARS):
        data = monthly[monthly["Year"] == year].set_index("Month").reindex(range(1,13))
        offset = (i - 2) * bar_width
        ax.bar(x + offset, data["Total"], width=bar_width,
               color=PALETTE[year], label=str(year), alpha=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels(MONTH_ABBR, fontsize=8)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.legend(fontsize=8, framealpha=0.6, ncol=5)
    style_ax(ax, "Average Daily Patrons by Month & Year", ylabel="Avg Daily Patrons")


def plot_hourly_heatmap(ax, hourly):
    # Heatmap: average patrons by hour of day x month.
    pivot = (hourly.groupby(["Month","Hour"])["Sales"].mean().unstack(fill_value=0))
    pivot = pivot.reindex(range(1,13)).reindex(columns=range(7,23), fill_value=0)
    im = ax.imshow(pivot.values, aspect="auto", cmap="YlOrRd", origin="upper")
    ax.set_yticks(range(12))
    ax.set_yticklabels(MONTH_ABBR, fontsize=8)
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels([f"{h}:00" for h in pivot.columns], fontsize=7, rotation=45, ha="right")
    plt.colorbar(im, ax=ax, label="Avg Patrons", shrink=0.8)
    ax.set_title("Avg Hourly Traffic — Month × Hour (all years)",
                 fontsize=11, fontweight="bold", pad=8)
    ax.tick_params(length=0)


def plot_dow_box(ax, totals):
    # Box-plot of total daily patrons by day of week.
    ordered = [d for d in DAY_ORDER if d in totals["DayOfWeek"].unique()]
    data = [totals.loc[totals["DayOfWeek"] == d, "Total"].dropna().values for d in ordered]
    bp = ax.boxplot(data, patch_artist=True, medianprops={"color":"black","linewidth":1.5},
                    flierprops={"marker":"o","markersize":3,"alpha":0.4})
    colors = plt.cm.Set2(np.linspace(0,1,7))
    for patch, c in zip(bp["boxes"], colors):
        patch.set_facecolor(c)
        patch.set_alpha(0.8)
    ax.set_xticks(range(1, len(ordered)+1))
    ax.set_xticklabels([d[:3] for d in ordered], fontsize=8)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    style_ax(ax, "Daily Patron Distribution by Day of Week", ylabel="Total Patrons")


# Some extra visualization ideas brainstormed by AI
def plot_yoy_annual(ax, totals):
    # Year-over-year bar chart of annual totals with % change labels.
    annual = totals.groupby("Year")["Total"].sum().reindex(YEARS)
    bars = ax.bar(annual.index, annual.values,
                  color=[PALETTE[y] for y in YEARS], width=0.6, alpha=0.9)
    # % change labels
    for i, (year, val) in enumerate(annual.items()):
        if i > 0:
            prev = annual.iloc[i-1]
            if prev > 0:
                pct = (val - prev) / prev * 100
                sign = "+" if pct >= 0 else ""
                ax.text(year, val + annual.max()*0.01,
                        f"{sign}{pct:.0f}%", ha="center", va="bottom", fontsize=8,
                        color="green" if pct >= 0 else "red")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v/1000):,}k"))
    style_ax(ax, "Annual Total Patrons (Year-over-Year)", ylabel="Total Patrons")
    ax.set_xticks(YEARS)
    ax.set_xticklabels(YEARS, fontsize=9)

def plot_top_days(ax, totals, n=15):
    # Horizontal bar of busiest individual days across all years.
    top = totals.nlargest(n, "Total").sort_values("Total")
    labels = top["Date"].dt.strftime("%b %d, %Y")
    colors = [PALETTE.get(y, "grey") for y in top["Year"]]
    bars = ax.barh(range(n), top["Total"].values, color=colors, alpha=0.9)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=8)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    # Legend for year colours
    from matplotlib.patches import Patch
    legend_els = [Patch(facecolor=PALETTE[y], label=str(y)) for y in YEARS if y in top["Year"].values]
    ax.legend(handles=legend_els, fontsize=8, framealpha=0.6)
    style_ax(ax, f"Top {n} Busiest Days (All Years)", xlabel="Total Patrons")


def plot_weekly_heatmap(ax, totals):
    # Calendar heatmap of weekly totals per year.
    weekly = (totals.groupby(["Year","Week"])["Total"]
                    .sum()
                    .reset_index())
    pivot = weekly.pivot(index="Year", columns="Week", values="Total").fillna(0)
    pivot = pivot.reindex(YEARS).reindex(columns=range(1,54), fill_value=0)
    im = ax.imshow(pivot.values, aspect="auto", cmap="Blues", origin="upper")
    ax.set_yticks(range(len(YEARS)))
    ax.set_yticklabels(YEARS, fontsize=8)
    ax.set_xticks(range(0, 53, 4))
    ax.set_xticklabels([f"Wk {w+1}" for w in range(0,53,4)], fontsize=7, rotation=45, ha="right")
    plt.colorbar(im, ax=ax, label="Weekly Patrons", shrink=0.8,
                 format=mticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.set_title("Weekly Patron Count by Year", fontsize=11, fontweight="bold", pad=8)
    ax.tick_params(length=0)


# Save a single figure
def save_fig(fig, path):
    fig.savefig(path, dpi=150, bbox_inches="tight")
    print(f"  Saved to {path}")
    plt.show()
    plt.close(fig)


# Assemble figures
def main():
    data_dir = find_data_dir()

    print(f"Loading data from: {data_dir}")
    hourly, totals = load_data(data_dir)
    print(f"  Hourly rows : {len(hourly):,}  ({hourly['Datetime'].min().date()} → {hourly['Datetime'].max().date()})")
    print(f"  Daily rows  : {len(totals):,}   ({totals['Date'].min().date()} → {totals['Date'].max().date()})")
    print()

    charts = [
        # (filename, figsize, title, plot_fn, data)
        ("01_daily_timeseries.png", (14, 5), "Daily Patron Count — 7-Day Rolling Average", plot_daily_timeseries, totals),
        ("02_monthly_avg.png", (14, 6), "Average Daily Patrons by Month & Year", plot_monthly_avg, totals),
        ("03_hourly_heatmap.png", (10, 6), "Avg Hourly Traffic — Month x Hour (all years)", plot_hourly_heatmap, hourly),
        ("04_day_of_week.png", (10,  6), "Daily Patron Distribution by Day of Week", plot_dow_box, totals),
        ("05_annual_totals.png", (10, 6), "Annual Total Patrons (Year-over-Year)", plot_yoy_annual, totals),
        ("06_top_days.png", (10, 7), "Top 15 Busiest Days (All Years)", plot_top_days, totals),
        ("07_weekly_heatmap.png", (18, 4), "Weekly Patron Count by Year", plot_weekly_heatmap, totals),
    ]

    print(f"Saving {len(charts)} charts to {data_dir}\n")
    for filename, figsize, title, plot_fn, data in charts:
        fig, ax = plt.subplots(figsize=figsize)
        plot_fn(ax, data)
        save_fig(fig, data_dir / filename)

    print("\nDone.")


if __name__ == "__main__":
    main()
