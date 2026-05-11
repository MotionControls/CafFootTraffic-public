#Dylan Smith
from collections import deque
import xml.etree.ElementTree as ET
import re
import pandas as pd

workbook = 'caf/CAF Patron Count 2021-2025/xl/'

# String processing
# All the strings the workbook uses are stored in sharedStrings.xml for interning.
# The strings not only need to be converting into date and time objects, but their positions within the list needs to be
# saved since the sheets contain indexes to this list
string_root = ET.parse(workbook + 'sharedStrings.xml').getroot()

sheet_strings = [el.find('{*}t').text for el in string_root]

caf_dates = {i:pd.to_datetime(d[6:]) for i,d in enumerate(sheet_strings) if d.startswith('Date: ')}

time_parse = re.compile('(\\d{1,2}):00 -')
caf_times = [time_parse.match(t_str) for t_str in sheet_strings]
caf_times = {i:pd.to_timedelta(int(t[1]), 'h') for i, t in enumerate(caf_times) if t is not None}

# Finds the cells with date and time values based on what columns the cells span
ref_parse = re.compile('([A-Z])(\\d{2,4}):([B-Z])\\d{2,4}')
def classify(match):
    if match[1] == 'A' and match[3] in ['S', 'Q']:
        return 'date'
    elif match.group(1, 3) == ('B', 'C'):
        return 'time'
    else: return 'other'

current_date = None
df_rows = deque()

for sheet_i in range(1, 5):
    sheet_root = ET.parse(workbook + f'worksheets/sheet{sheet_i}.xml').getroot()

    # Categorizes rows based on if they contain a date or a time & sales pair
    parsed_cell_refs = [ref_parse.match(m.attrib['ref']) for m in sheet_root.find('{*}mergeCells')]
    classed_rows = {int(m[2]): classify(m) for m in parsed_cell_refs if m is not None and classify(m) != 'other'}

    # Sheet data processing
    for row in sheet_root.find('{*}sheetData'):
        row_i = int(row.attrib['r'])
        if row_i in classed_rows.keys():
            if classed_rows[row_i] == 'date':
                date_i = int(row.find(f"{{*}}c[@r='A{row_i}']/{{*}}v[1]").text)
                current_date = caf_dates[date_i]
            elif classed_rows[row_i] == 'time':
                if current_date is None:
                    raise ValueError('No date provided')

                time_i = int(row.find(f"{{*}}c[@r='B{row_i}']/{{*}}v[1]").text)
                sales  = int(row.find(f"{{*}}c[@r='D{row_i}']/{{*}}v[1]").text)
                df_rows.append([current_date + caf_times[time_i], sales])
    current_date = None

caf_df = pd.DataFrame(df_rows, columns=['date', 'sales'])
caf_df.to_csv('caf/Caf Patron Count 2021-2025.csv')
