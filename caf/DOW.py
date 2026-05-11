import pandas as pd

weekDays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

dow_dfs = []

for year in range(2021, 2026):
    df = pd.read_csv(f'csvs/{year}_totals.csv')[['Date', 'Total']]
    df['Date'] = pd.to_datetime(df['Date'])
    df['DayOfWeek'] = df['Date'].dt.dayofweek.apply(weekDays.__getitem__)
    dow_dfs.append(df)
    
all_years = pd.concat(dow_dfs)

all_years.to_csv('complete_totals_days.csv', index=False)