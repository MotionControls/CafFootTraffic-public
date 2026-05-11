# Author - Alex Redd
# Purpose - To add a column to the 2021_totals.csv that will contain the day of the week for each date.

import pandas as pd

df = pd.read_csv('2021_totals.csv')

daysOfTheWeek = []
# 0 = Sunday, 1 = Monday, 2 = Tuesday, 3 = Wednesday, 4 = Thursday, 5 = Friday, 6 = Saturday
day = 4 # The data starts at 2021-01-14 which is a Thursday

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
	if value == '2021-03-12':
		day = 0 # The data skips from 2021-3-12 to 2021-3-21 which is a Sunday
	elif value == '2021-05-07':
		day = 5 # The data skips from 2021-5-7 to 2021-5-28 which is a Friday
	elif value == '2021-05-28':
		day = 3 # The data skips from 2021-5-28 to 2021-6-02 which is a Wednesday
	elif value == '2021-06-04':
		day = 0 # The data skips from 2021-6-04 to 2021-6-06 which is a Sunday
	elif value == '2021-06-06':
		day = 2 # The data skips from 2021-6-06 to 2021-6-08 which is a Tuesday
	elif value == '2021-06-09':
		day = 2 # The data skips from 2021-6-09 to 2021-6-15 which is a Tuesday
	elif value == '2021-06-15':
		day = 4 # The data skips from 2021-6-15 to 2021-6-17 which is a Thursday
	elif value == '2021-06-19':
		day = 1 # The data skips from 2021-6-19 to 2021-6-21 which is a Monday
	elif value == '2021-07-02':
		day = 2 # The data skips from 2021-7-02 to 2021-7-06 which is a Tuesday
	elif value == '2021-11-23':
		day = 0 # The data skips from 2021-11-23 to 2021-11-28 which is a Sunday
	elif value == '2021-12-11':
		day = 1 # The data skips from 2021-12-11 to 2021-12-13 which is a Monday
df['Day'] = daysOfTheWeek
df.to_csv('2021_totals_days.csv')
