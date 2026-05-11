# Brynn Rogers

import pandas as pd
from datetime import datetime
import os

def formatDf(base, export: str = None):
    # Guess we doing indexing now.
    baseFormat = base.iloc[8:,:4]
    baseFormat.columns = ["Date", "Time Range", "irr", "Sales / Totals"]
    baseFormat = baseFormat.drop("irr", axis=1)
    baseFormat.reindex()

    dfHourly = pd.DataFrame(columns=["Datetime", "Sales"])
    dfTotals = pd.DataFrame(columns=["Date", "Total"])

    curDate = None
    for i in range(len(baseFormat)):
        # https://www.geeksforgeeks.org/python/python-datetime-strptime-function/
        
        if(pd.isna(baseFormat.iloc[i,0])):          # Check if getting timerange.
            # Skip if we're still at the start of the file, or its the row before totals.
            if(curDate == None or pd.isna(baseFormat.iloc[i,1])): continue

            # Get date.
            time = baseFormat.iloc[i,1]
            time = time[:time.find(":")+3] + ";" + curDate
            date = datetime.strptime(time, "%H:%M;%m/%d/%Y")

            # Append to df.
            dfHourly.loc[len(dfHourly)] = [date.strftime("%Y-%m-%d %H:%M"), baseFormat.iloc[i,2]]
        else:
            if("Date" in baseFormat.iloc[i,0]):     # Check if updating date.
                # Strip date as string.
                date = baseFormat.iloc[i,0]
                curDate = date[date.find(":")+2:]
                
                # Skip rest of loop.
                continue
            elif("Totals" in baseFormat.iloc[i,0]): # Check if getting total.
                # Grab total, append to df.
                total = baseFormat.iloc[i,2]
                dfTotals.loc[len(dfTotals)] = [datetime.strptime(curDate, "%m/%d/%Y"), total]
                
                # Skip rest of loop.
                continue

    if(export):
        dfHourly.to_csv(export + "_hourly.csv")
        dfTotals.to_csv(export + "_totals.csv")

    return dfHourly, dfTotals

# Get files.
filePath = "caf/" if os.path.isdir("caf") else ""
file2021 = pd.read_excel(filePath + "Patron Count - CAF-2021.xls", header=None, dtype=str)
file2022 = pd.read_excel(filePath + "Patron Count - CAF-2022.xls", header=None, dtype=str)
file2024 = pd.read_excel(filePath + "Patron Count - CAF- 2024.xls", header=None, dtype=str) # Includes both '23 and '24,
file2025 = pd.read_excel(filePath + "Patron Count - CAF-2025.xls", header=None, dtype=str)

hourly21, totals21 = formatDf(file2021)
hourly22, totals22 = formatDf(file2022)
hourly24, totals24 = formatDf(file2024)
hourly25, totals25 = formatDf(file2025)

hourlyComplete = pd.concat([hourly21, hourly22, hourly24, hourly25])
hourlyComplete.to_csv(filePath + "complete_hourly.csv")

totalsComplete = pd.concat([totals21, totals22, totals24, totals25])
totalsComplete.to_csv(filePath + "complete_totals.csv")