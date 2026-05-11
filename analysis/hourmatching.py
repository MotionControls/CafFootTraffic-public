# Brynn Rogers
# This MUST be run from root.

import pandas as pd
from datetime import datetime
import sqlite3 as sq3

# Get files.
cafHourly = pd.read_csv("caf/complete_hourly.csv", index_col=0)
cafHourly["Datetime"] = pd.to_datetime(cafHourly["Datetime"])

dbConnection = sq3.connect("weather/NOAA_Data.sqlite")
weatherHourly = pd.read_sql_query("SELECT * FROM NOAA_Weather", dbConnection)
weatherHourly["Date"] = pd.to_datetime(weatherHourly["Date"])
dbConnection.close()

# Strip weather of dates that aren't in Caf.
# This is gross but it works.
stripCaf = cafHourly["Datetime"].apply(lambda dt : dt.date())
cafHourly["STRP_DATE"] = stripCaf
stripCaf = stripCaf.unique()

stripWeather = weatherHourly["Date"].apply(lambda dt : dt.date())
weatherHourly["STRP_DATE"] = stripWeather[stripWeather.isin(stripCaf)]
weatherHourly = weatherHourly[~weatherHourly["STRP_DATE"].isna()]

# Setup new df.
matchCol = weatherHourly.columns.to_list()
matchCol.append("Sales")
matchCol.append("SalesTime")
matchCol.remove("STRP_DATE")
matchDf = pd.DataFrame(columns=matchCol)

# Turn off chained assignment warning.
# This clogs the terminal and the program works as intended.
pd.set_option("mode.chained_assignment", None)

# Populate new df.
hourRange = 0
logfile = open("logs/hourmatching.log", "w")
logfile.write(f"Generated on {datetime.now()}.\n=====\n")
for row in cafHourly.itertuples():
    entries = weatherHourly[weatherHourly["STRP_DATE"] == row.STRP_DATE]
    entries["HOUR"] = entries["Date"].apply(lambda dt : dt.hour)
    
    if(hourRange > 0):
        entries = entries[entries["HOUR"].isin(range(row.Datetime.hour - hourRange, row.Datetime.hour + hourRange))]
    else:
        entries = entries[entries["HOUR"] == row.Datetime.hour]
    
    entries = entries.drop(columns=["HOUR", "STRP_DATE"])
    entries["Sales"] = row.Sales
    entries["SalesTime"] = row.Datetime.strftime("%Y-%m-%d %H:%M:%S")

    matchDf = pd.concat([matchDf, entries])
    logfile.write(f"{entries}")
matchDf.to_csv("analysis/matches.csv")
logfile.close()