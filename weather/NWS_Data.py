#Dylan Smith
import requests as rq
import pandas as pd
import sqlite3 as sql

db = sql.connect('NWS.sqlite', check_same_thread=False)
NWS_url = 'https://api.weather.gov/stations/KSRB/observations'
insertions = 'delete_rows'

while True:
    NWS_rq = rq.get(NWS_url)

    if NWS_rq.status_code != 200:
        print('ERROR: ' + str(NWS_rq.status_code) + ' ' + NWS_url + '\n')

    NWS_json = NWS_rq.json()

    NWS_df = pd.json_normalize(NWS_json['features'])

    prop_cut = lambda p: p[11:] if p.startswith('properties.') else p
    NWS_df.columns = map(prop_cut, NWS_df.columns)
    NWS_df = NWS_df.set_index('timestamp')
    
    presentWeather = NWS_df['presentWeather'][NWS_df['presentWeather'].str.len()>0]
    presentWeather = presentWeather.explode()

    NWS_weather = pd.json_normalize(presentWeather)[['intensity', 'modifier', 'weather']]
    NWS_weather.index = presentWeather.index
    NWS_weather = NWS_weather.reset_index()

    NWS_df.columns = NWS_df.columns.str[:-6]
    NWS_df = NWS_df[['temperature', 'windSpeed', 'windGust', 'relativeHumidity']]
    NWS_df = NWS_df.reset_index()

    NWS_df.to_sql('NWS_Climate', con=db, if_exists=insertions, index=False)
    NWS_weather.to_sql('NWS_Weather', con=db, if_exists=insertions, index=False)
    db.commit()

    insertions = 'append_rows'

    print(NWS_url + ' recorded\n')
    
    if 'pagination' in NWS_json and 'next' in NWS_json['pagination'] and not NWS_json['pagination']['next'] in ['', NWS_url]:
        NWS_url = NWS_json['pagination']['next']
    else:
        print('Done!')