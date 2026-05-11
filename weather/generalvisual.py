# Brynn Rogers

import pandas as pd
import matplotlib.pyplot as plt
import os, datetime

def plot_year(df, dateLabel, dataLabel, year):
    clone = df[df[dateLabel].dt.year == year]
    clone.set_index(dateLabel)
    
    clone[dateLabel] = clone[dateLabel].astype(int)
    origin = clone[dateLabel].iloc[0]
    clone[dateLabel] -= origin
    plt.plot(clone[dateLabel], clone[dataLabel], label=str(year))

# Check if running from project root.
filePath = "weather/" if os.path.isdir("weather") else ""
filePath += "NOAA_Daily.csv"

# Get relevant data.
dfDaily = pd.read_csv(filePath)
dfDaily.dropna()
dfDaily["DATE"] = pd.to_datetime(dfDaily["DATE"])
dfDaily = dfDaily[dfDaily["STATION"] == "USC00402009"]

# Get 2021 Data.
dfPrcp = dfDaily[["DATE", "PRCP"]]

plt.xlabel("Year Progress")
plt.ylabel("Precipitation (Inches)")

plot_year(dfPrcp, "DATE", "PRCP", 2021)
plot_year(dfPrcp, "DATE", "PRCP", 2022)
plt.legend()
plt.show()

plot_year(dfPrcp, "DATE", "PRCP", 2023)
plot_year(dfPrcp, "DATE", "PRCP", 2024)
plt.legend()
plt.show()

plot_year(dfPrcp, "DATE", "PRCP", 2025)
plt.legend()
plt.show()