#Dylan Smith
import pandas as pd
import sqlite3 as sql
import scipy.interpolate as sp

con = sql.connect('weather/NOAA_Data.sqlite')

climate_df = pd.read_sql('SELECT Date, WindSpeed, DewPoint, Temperature FROM NOAA_Weather', con)
climate_df['Date'] = pd.to_datetime(climate_df['Date'])

hourly_df = climate_df.resample('h', on='Date').mean().round(1)
hourly_nas = hourly_df.isna()
hourly_gaps = pd.DataFrame(0, index=hourly_df.index, columns=hourly_df.columns)
hourly_gaps += (hourly_nas & ~hourly_nas.shift(1, fill_value=False)).astype(int)
hourly_gaps += (hourly_nas & ~hourly_nas.shift(-1, fill_value=False)).astype(int)*2
hourly_gaps = hourly_gaps.reset_index().reset_index(names='Hours')
hourly_gaps = hourly_gaps.melt(['Hours', 'Date'], var_name='Metric', value_name='EdgeType')
hourly_gaps = hourly_gaps[hourly_gaps['EdgeType'] != 0]