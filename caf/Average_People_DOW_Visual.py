# Author: Alex Redd

import pandas as pd
import matplotlib.pyplot as plt

# Load Dataset
df = pd.read_csv('complete_totals_days.csv', index_col=0)

# Calculate the mean total people for each day of the week
avg_per_day = df.groupby('Day')['Total'].mean()

# Make sure the chart is ordered Monday - Sunday
days_order = [
    'Monday', 'Tuesday', 'Wednesday', 'Thursday', 
    'Friday', 'Saturday', 'Sunday'
]

# Put the data in order by the day of the week
avg_per_day = avg_per_day.reindex(days_order)

# Make the bar chart
plt.figure(figsize=(10, 6))
avg_per_day.plot(kind='bar', color='skyblue', edgecolor='navy')
plt.title('Average Customers by Day of the Week', fontsize=14)
plt.xlabel('Day of the Week', fontsize=12)
plt.ylabel('Average Customers', fontsize=12)
plt.xticks(rotation=45)
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Adjust layout to prevent clipping of labels
plt.tight_layout()

# Display the plot
plt.show()