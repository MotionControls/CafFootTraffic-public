#Dylan Smith

import pandas as pd
import sqlite3 as sql

# NOAA Daily Weather Data
# daily = pd.read_csv('weather/NOAA_Daily.csv', sep=',')
# cdaily = daily[daily['NAME'].str.startswith("COOKEVILLE")]
# daily = daily.dropna(axis=1, how='all')
# daily = daily[['STATION', 'NAME', 'DATE', 'PRCP', 'SNOW', 'SNWD', 'TMAX', 'TMIN', 'TOBS']]
# main_station_csv = daily[daily['STATION'] == 'USC00402009']


# NOAA hourly weather data retrival and formatting
hourly = pd.read_csv('weather/NOAA_Hourly.csv', sep=',', dtype={'AA1': str})
hourly = hourly[['DATE', 'AA1', 'AT1', 'AT2', 'AT3', 'AU1', 'AW1', 'DEW', 'OC1', 'TMP', 'WND']]
hourly = hourly.rename(columns={'DATE': 'Date'})

# Some columns contain multiple pieces of data per cell, these are split into separate columns which replace the original ones
hourly[['PrecipitationPeriod', 'PrecipitationDepth', 'PrecipitationCondition', 'PrecipitationQuality']] = hourly['AA1'].str.split(',', expand=True)
hourly = hourly.drop(columns=['AA1','PrecipitationPeriod', 'PrecipitationCondition', 'PrecipitationQuality'])

hourly[['PrecipitationIntensity', 'PrecipitationModifier', 'PrecipitationType', 'PrecipitationObscuration', 'OtherPrecipitation',
        'PrecipitationCombination', 'PrecipitationQuality']] = hourly['AU1'].str.split(',', expand=True)
hourly = hourly.drop(columns=['AU1', 'PrecipitationQuality', 'OtherPrecipitation'])

hourly[['WindDirection', 'WindDirectionQuality', 'WindType', 'WindSpeed', 'WindSpeedQuality']] = hourly['WND'].str.split(',', expand=True)
hourly = hourly.drop(columns=['WND', 'WindDirection', 'WindDirectionQuality', 'WindSpeedQuality'])

# Extract main values from columns with multiple pieces of data and drop the uneccessary trailing quality flags
qualifieds = {'AW1': 'AutomatedReport', 'DEW': 'DewPoint', 'TMP': 'Temperature', 'OC1': 'WindGust'}

for raw, final in qualifieds.items():
    hourly[[final, final+' Quality']] = hourly[raw].str.split(',', expand=True)
    hourly = hourly.drop(columns=[raw, final+' Quality'])

# Cast nullable columns to Int64 to allow for missing values, unlike the standard int
for numeric in ['PrecipitationDepth', 'WindSpeed', 'DewPoint', 'Temperature', 'WindGust', 'AutomatedReport']:
    hourly[numeric] = hourly[numeric].astype('Int64')

# Handle missing values, which are represented as 9999 in the original data
for missing9 in ['DewPoint', 'Temperature', 'WindSpeed']:
    hourly.loc[hourly[missing9]==9999, missing9] = pd.NA

# scale DewPoint and Temperature to degress, instead of tenths of degrees as they are in the original data
for temp in ['DewPoint', 'Temperature']:
    hourly[temp] = hourly[temp]//10

# The original data is stored as integers in several categories which is not very intuitive to read, so we will create new categories of strings and map the integers to the appropriate category value
i_categories = {'PrecipitationIntensity':
                    ['Not Reported', 'Light', 'Moderate', 'Heavy', 'Vicinity'],
              'PrecipitationModifier':
                  ['None', 'Shallow', 'Partial', 'Patches', 'Low Drifting', 'Blowing', 'Showers', 'Thunderstorm', 'Freezing'],
              'PrecipitationType':
                    ['None', 'Drizzle', 'Rain', 'Snow', 'Snow Grains', 'Ice Crystals', 'Ice Pellets', 'Hail', 'Small Hail and/or Snow Pellets', 'Unknown'],
              'PrecipitationObscuration':
                    ['None', 'Mist', 'Fog', 'Smoke', 'Volcanic Ash', 'Widespread Dust', 'Sand', 'Haze', 'Spray'],
              'PrecipitationCombination':
                    ['Not combined', 'Beginning of weather combination', 'Combined with a previous weather element']}

# Sort the integers into their appropriate categories based on value, and replace the original integer values with the category values. Missing values are represented with '9' and are given a value of NA
for category_name, category_values in i_categories.items():
    categorize = lambda i: pd.NA if i in ['9'] or pd.isna(i) else category_values[int(i)]
    hourly[category_name] = hourly[category_name].apply(categorize)

# Reformat wind type codes to labels that are easy to understand
wind_type = {'A': 'Abridged Beaufort', 'B': 'Beaufort', 'C': 'Calm', 'H': '5 Minute Average','N': 'Normal',
             'R': '60 Minute Average', 'Q': 'Squall', 'T': '180 Minute Average', 'V': 'Variable'}

# Map the wind type data to the appropriate labels, with missing values handled the same way as previously ('9' is mapped to NA)
hourly['WindType'] = hourly['WindType'].apply(lambda c: pd.NA if c=='9' else wind_type[c])

# Isolate necessary weather columns
weather = hourly[['Date', 'AT1', 'AT2', 'AT3']]
hourly = hourly.drop(columns=['AT1', 'AT2', 'AT3'])

#Handling missing values
hourly = hourly.set_index('Date')
hourly = hourly.dropna(how='all')
hourly = hourly.reset_index()

hourly_na = hourly[['WindSpeed', 'Temperature', 'DewPoint']].isna().unstack()
hourly_na = hourly_na[hourly_na]

#Formatting weather table
weather = pd.melt(weather, id_vars='Date', value_name='WEATHER')
weather = weather.dropna()

# Split the weather codes to extract the Type code
weather[['Source','Type', 'Abbreviation', 'Quality']] = weather['WEATHER'].str.split(',', expand=True)
weather = weather[['Date', 'Type']]

# Map the integer weather codes to descriptive strings
weather_types = ['None', 'Fog', 'Heavy Fog', 'Thunder', 'Ice Pellets, Sleet, or Small Hail', 'Hail', 'Glaze/Rime',
                 'Dust, Ash, or Sand', 'Smoke or Haze', 'Drifting Snow', 'Tornado, Water Spout, or Funnel Cloud',
                 'High Winds', 'Blowing Spray', 'Mist', 'Drizzle', 'Freezing Drizzle', 'Rain', 'Freezing Rain', 'Snow',
                 'Unknown', 'None','Ground Fog', 'Ice or Freezing Fog']

weather['Type'] = weather['Type'].apply(lambda i: weather_types[int(i)])

#Saving to SQLite
con = sql.connect('weather/NOAA_Data.sqlite')
hourly.to_sql('NOAA_Weather', con, index=False, if_exists='delete_rows')
weather.to_sql('Unstacked_Weather', con, index=False, if_exists='delete_rows')

# Commit and close the connection to the database
con.commit()
con.close()