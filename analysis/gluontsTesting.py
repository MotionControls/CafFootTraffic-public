# Author: Alex Redd
# DO NOT EVER run this on your local machine. It will take an absurd amount of time to train if you do. Use the NAIRR GPU cluster if you want to adjust this model.
# These top two lines esure that this file can run on the basic Python 3 kernel in the NAIRR GPU cluster
#%pip install "gluonts [torch]"
#%pip install --upgrade numpy scipy
# This file is outdated. Look at gluontsTesting.ipynb for the final version of this code.
import pandas as pd
import matplotlib.pyplot as plt
from gluonts.dataset.pandas import PandasDataset
from gluonts.dataset.split import split
from gluonts.torch import DeepAREstimator
from gluonts.torch.distributions import NegativeBinomialOutput

# This hides a warning that PyTorch gives to GluonTS. The warning is not something we can do anything about, so I filter it so it's not ugly when run
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="gluonts.torch.util")

# Load and Clean
df = pd.read_csv("matches.csv", low_memory=False)
df["Date"] = pd.to_datetime(df["Date"])
df.set_index("Date", inplace=True)
df.sort_index(inplace=True)

# Resample to 20-minute intervals
df_resampled = df["Sales"].resample("20min").sum().fillna(0).to_frame()

# Create Dataset
dataset = PandasDataset(df_resampled, target="Sales", freq="20min")

# Split for Testing
prediction_length = 12 # Predict 4 hours into the future
training_data, test_gen = split(dataset, offset=-144)
test_data = test_gen.generate_instances(prediction_length=prediction_length, windows=3)

# Define and Train the Model
model = DeepAREstimator(
    prediction_length=prediction_length,
    context_length=144, # Look at the previous 48 hours to make a prediction
    freq="20min",
    distr_output=NegativeBinomialOutput(), # Helps the model with data that is always positive
    batch_size = 128,
    lr = 1e-4,
    weight_decay = 1e-8,
    trainer_kwargs={"max_epochs": 30}
).train(training_data)

# Predict
forecasts = list(model.predict(test_data.input))

# Visualization
plt.figure(figsize=(12, 6))

# Plot the data
plt.figure(figsize=(15, 7))

# Plot the historical data
plt.plot(df_resampled.index, df_resampled["Sales"], color="black", label="Historical Sales", linewidth=0.5, alpha=0.6)

# Plot the forecasts
for forecast in forecasts:
    forecast.plot(color='g')

plt.title("GluonTS Test Predictions")
plt.xlabel("Date")
plt.ylabel("Sales")
plt.legend(loc="upper left")

# This helps actually see the predictions
plt.xlim(df_resampled.index[-500], df_resampled.index[-1]) 

plt.grid(True, alpha=0.2)
plt.show()

# AI Usage Note: 
# Google Gemini was used to help debug an issue when creating the dataset and gave a basic version of line 16 that I edited to use our data
# It also helped me understand and write the plot of the predictions and the historical data