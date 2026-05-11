#Author: Alex Redd
#Purpose: Combine the totals_days csvs into one complete csv

import pandas as pd
import glob
import os

list_dfs = []
path = os.getcwd()
all_files = glob.glob(os.path.join(path, "*days.csv"))

df = pd.concat((pd.read_csv(f) for f in all_files), ignore_index=True, sort=False)
df = df[['Date', 'Total', 'Day']]
df.to_csv('complete_totals_days.csv')