import pdfplumber as pdf
import pandas as pd
from collections import deque

queue = deque()

for semester in ['fall 2025', 'spring 2026']:
    with pdf.open(f'Menu for {semester}.pdf') as menu:
        def fixText(s): return s.replace('\n', ' ')[:-3].strip()
        def dow2date(n): return sunday + pd.to_timedelta(n, 'days')
    
        for page in menu.pages[1:]:
            table = page.extract_table()
            sunday = pd.to_datetime(table[1][0].split()[1][1:-1])
    
            for row in table[2:]:
                subhead = [s.strip() for s in row[0].split(':')]
                if len(subhead) == 2 and subhead[0] in ['Breakfast', 'Lunch', 'Dinner', 'Everyday']:
                    period  = subhead[0]
                    station = subhead[1]
                    continue
        
                items = [(dow2date(n), period, station, fixText(row[n])) for n in range(7) if row[n] not in [None, '']]
                queue.extend(items)

            
df = pd.DataFrame(queue, columns=['Date', 'Period', 'Station', 'Menu Item'])

df.to_csv('Caf Menu History.csv', index=False)
