# Author - Alex Redd
# Purpose - To add a column to the 2022_totals.csv that will contain the day of the week for each date.

import pandas as pd

df = pd.read_csv('2025_totals.csv')

daysOfTheWeek = []
# 0 = Sunday, 1 = Monday, 2 = Tuesday, 3 = Wednesday, 4 = Thursday, 5 = Friday, 6 = Saturday
day = 2 # The data starts at 2025-01-14 which is a Tuesday

for value in df['Date']:
	if day == 0:
		daysOfTheWeek.append('Sunday')
	elif day == 1:
		daysOfTheWeek.append('Monday')
	elif day == 2:
		daysOfTheWeek.append('Tuesday')
	elif day == 3:
		daysOfTheWeek.append('Wednesday')
	elif day == 4:
		daysOfTheWeek.append('Thursday')
	elif day == 5:
		daysOfTheWeek.append('Friday')
	elif day == 6:
		daysOfTheWeek.append('Saturday')
	day = (day + 1) % 7
	if value == '2025-03-14':
		day = 0 # The data skips from 2025-03-14 to 2025-03-23 which is a Sunday
	elif value == '2025-05-09':
		day = 2 # The data skips from 2025-05-09 to 2025-05-20 which is a Tuesday
	elif value == '2025-05-21':
		day = 0 # The data skips from 2025-05-21 to 2025-05-25 which is a Sunday
	elif value == '2025-05-30':
		day = 1 # The data skips from 2025-05-30 to 2025-06-02 which is a Monday
	elif value == '2025-06-06':
		day = 0 # The data skips from 2025-06-06 to 2025-06-08 which is a Sunday
	elif value == '2025-06-13':
		day = 1 # The data skips from 2025-06-13 to 2025-06-16 which is a Monday
	elif value == '2025-06-19':
		day = 1 # The data skips from 2025-06-19 to 2025-06-23 which is a Monday
	elif value == '2025-06-27':
		day = 1 # The data skips from 2025-06-27 to 2025-06-30 which is a Monday
	elif value == '2025-07-02':
		day = 2 # The data skips from 2025-07-02 to 2025-07-08 which is a Tuesday
	elif value == '2025-07-10':
		day = 1 # The data skips from 2025-07-10 to 2025-07-14 which is a Monday
	elif value == '2025-07-17':
		day = 2 # The data skips from 2025-07-17 to 2025-07-22 which is a Tuesday
	elif value == '2025-07-22':
		day = 4 # The data skips from 2025-07-22 to 2025-07-24 which is a Thursday
	elif value == '2025-07-25':
		day = 1 # The data skips from 2025-07-25 to 2025-07-28 which is a Monday
	elif value == '2025-11-25':
		day = 0 # The data skips from 2025-11-25 to 2025-11-30 which is a Sunday
	


df['Day'] = daysOfTheWeek
df.to_csv('2025_totals_days.csv', index=False)
