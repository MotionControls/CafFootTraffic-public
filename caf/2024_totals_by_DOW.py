# Author - Alex Redd
# Purpose - To add a column to the 2022_totals.csv that will contain the day of the week for each date.

import pandas as pd

df = pd.read_csv('2024_totals.csv')

daysOfTheWeek = []
# 0 = Sunday, 1 = Monday, 2 = Tuesday, 3 = Wednesday, 4 = Thursday, 5 = Friday, 6 = Saturday
day = 0 # The data starts at 2023-01-08 which is a Sunday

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
	if value == '2023-03-10':
		day = 0 # The data skips from 2023-03-10 to 2023-03-19 which is a Sunday
	elif value == '2023-05-06':
		day = 3 # The data skips from 2023-05-06 to 2023-05-10 which is a Wednesday
	elif value == '2023-05-10':
		day = 1 # The data skips from 2023-05-10 to 2023-05-22 which is a Monday
	elif value == '2023-05-26':
		day = 2 # The data skips from 2023-05-26 to 2023-05-30 which is a Tuesday
	elif value == '2023-06-02':
		day = (day + 1) % 7 # The data skips the third
	elif value == '2023-06-09':
		day = (day + 1) % 7 # The data skips the tenth
	elif value == '2023-06-16':
		day = (day + 1) % 7 # The data skips the seventeenth
	elif value == '2023-06-23':
		day = (day + 1) % 7 # The data skips the twenty-fourth
	elif value == '2023-06-30':
		day = 1 # The data skips from 2023-06-30 to 2023-07-03 which is a Monday
	elif value == '2023-07-03':
		day = (day + 1) % 7 # The data skips the fourth
	elif value == '2023-07-07':
		day = 1 # The data skips from 2023-07-07 to 2023-07-10 which is a Monday
	elif value == '2023-07-14':
		day = 1 # The data skips from 2023-07-14 to 2023-07-17 which is a Monday
	elif value == '2023-07-21':
		day = 1 # The data skips from 2023-07-21 to 2023-07-24 which is a Monday
	elif value == '2023-07-28':
		day = (day + 1) % 7 # The data skips the twenty-ninth
	elif value == '2023-11-21':
		day = 0 # The data skips from 2023-11-21 to 2023-11-26 which is a Sunday
	elif value == '2023-12-08':
		day = 3 # data for 2023 ends and 2024 starts on 2024-01-03 which is a Wednesday
	elif value == '2024-01-03':
		day = 1 # data for skips from 2024-01-03 to 2024-01-08 which is a Monday
	elif value == '2024-03-08':
		day = 0 # data for skips from 2024-03-08 to 2024-03-17 which is a Sunday
	elif value == '2024-05-03':
		day = 1 # data for skips from 2024-05-03 to 2024-05-20 which is a Monday
	elif value == '2024-05-24':
		day = 2 # data for skips from 2024-05-24 to 2024-05-28 which is a Tuesday
	elif value == '2024-05-31':
		day = 1 # data for skips from 2024-05-31 to 2024-06-03 which is a Monday
	elif value == '2024-06-07':
		day = 1 # data for skips from 2024-06-07 to 2024-06-10 which is a Monday
	elif value == '2024-06-14':
		day = 1 # data for skips from 2024-06-14 to 2024-06-17 which is a Monday
	elif value == '2024-06-21':
		day = 1 # data for skips from 2024-06-21 to 2024-06-24 which is a Monday
	elif value == '2024-06-28':
		day = 1 # data for skips from 2024-06-28 to 2024-07-08 which is a Monday
	elif value == '2024-07-12':
		day = 1 # data for skips from 2024-07-12 to 2024-07-15 which is a Monday
	elif value == '2024-07-19':
		day = 1 # data for skips from 2024-07-19 to 2024-07-22 which is a Monday
	elif value == '2024-07-26':
		day = 1 # data for skips from 2024-07-26 to 2024-07-29 which is a Monday
	elif value == '2024-10-16':
		day = 6 # data for skips from 2024-10-16 to 2024-10-19 which is a Saturday
	elif value == '2024-11-26':
		day = 0 # data for skips from 2024-11-26 to 2024-12-01 which is a Sunday
	


df['Day'] = daysOfTheWeek
df.to_csv('2024_totals_days.csv', index=False)
