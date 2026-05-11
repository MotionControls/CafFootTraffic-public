# Author - Alex Redd
# Purpose - To add a column to the 2022_totals.csv that will contain the day of the week for each date.

import pandas as pd

df = pd.read_csv('2022_totals.csv')

daysOfTheWeek = []
# 0 = Sunday, 1 = Monday, 2 = Tuesday, 3 = Wednesday, 4 = Thursday, 5 = Friday, 6 = Saturday
day = 5 # The data starts at 2022-01-07 which is a Friday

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
	if value == '2022-01-07':
		day = 0 # The data skips from 2022-01-07 to 2022-01-09 which is a Sunday
	elif value == '2022-03-11':
		day = 0 # The data skips from 2022-03-11 to 2022-03-20 which is a Sunday
	elif value == '2022-05-07':
		day = 3 # The data skips from 2022-05-07 to 2022-06-01 which is a Wednesday
	elif value == '2022-06-01':
		day = 1 # The data skips from 2022-06-01 to 2022-06-06 which is a Monday
	elif value == '2022-07-01':
		day = 2 # The data skips from 2022-07-01 to 2022-07-05 which is a Tuesday
	elif value == '2022-07-09':
		day = (day + 1) % 7 # The data skips the 10th
	elif value == '2022-07-15':
		day = 1 # The data skips from 2022-07-15 to 2022-07-18 which is a Monday
	elif value == '2022-07-29':
		day = 1 # The data skips from 2022-07-29 to 2022-08-01 which is a Monday
	elif value == '2022-08-05':
		day = (day + 1) % 7
	elif value == '2022-11-22':
		day = 0 # The data skips from 2022-11-22 to 2022-11-27 which is a Sunday


df['Day'] = daysOfTheWeek
df.to_csv('2022_totals_days.csv', index=False)
