# Description: Short example for Time Series Analysis for Forestry Management Part 4 of 4.



from data_io import read_csv
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import TimeSeriesSplit
from statsmodels.tsa.arima.model import ARIMA
import logging
import matplotlib.pyplot as plt
import pandas as pd

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)



# Load sample dataset
df = read_csv('forest_data.csv', parse_dates=['date'], index_col='date')

# Plot the time series
df['tree_growth'].plot(title='Tree Growth Over Time')
plt.xlabel('Year')
plt.ylabel('Growth (cm)')
plt.show()


# Fit ARIMA model
model = ARIMA(df['biomass'], order=(1,1,1))
result = model.fit()

# Forecast and plot
forecast = result.forecast(steps=12)
plt.plot(df['biomass'], label='Observed')
plt.plot(forecast, label='Forecast', linestyle='dashed')
plt.legend()
plt.show()


# Load fire data
X = df[['temperature', 'humidity', 'wind_speed']]
y = df['fire_occurred']

tscv = TimeSeriesSplit(n_splits=5)
train_idx, test_idx = list(tscv.split(X))[ -1 ]
X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

# Train model
model = RandomForestClassifier()
model.fit(X_train, y_train)

# Predict and evaluate
y_pred = model.predict(X_test)
logger.info(f'Accuracy: {accuracy_score(y_test, y_pred):.2f}')
