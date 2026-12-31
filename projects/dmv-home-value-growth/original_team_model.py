# CDS 492 - Algorithm Development
# Residential Home-Value Growth Prediction

# Initialization
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import TimeSeriesSplit, cross_val_score


# Data Loading
base_dir = Path(__file__).resolve().parents[1]

zillow_path = base_dir / "Data" / "Zillow" / "Processed" / "zillow_data_cleaned.csv"
fred_path = base_dir / "Data" / "FRED" / "Processed" / "FRED_Combined_cleaned.csv"
acs_path = base_dir / "Data" / "ACS" / "Processed" / "ACS_data_cleaned.csv"

for path in (zillow_path, fred_path, acs_path):
    if not path.exists():
        raise FileNotFoundError(f"Cleaned data file not found: {path}")

zillow = pd.read_csv(zillow_path)
fred = pd.read_csv(fred_path)
acs = pd.read_csv(acs_path)

print("Zillow shape:", zillow.shape)
print("FRED shape:", fred.shape)
print("ACS shape:", acs.shape)

print("\nZillow missing values:", zillow.isna().sum().sum())
print("FRED missing values:", fred.isna().sum().sum())
print("ACS missing values:", acs.isna().sum().sum())

print("\nFRED Statistics")
print(fred.describe().round(2))


# Data Preparation
id_columns = [
    "RegionID", "SizeRank", "RegionName", "RegionType",
    "StateName", "State", "Metro", "StateCodeFIPS",
    "MunicipalCodeFIPS"
]

date_columns = zillow.columns[9:]

zillow_long = zillow.melt(
    id_vars=id_columns,
    value_vars=date_columns,
    var_name="DATE",
    value_name="ZHVI"
)

zillow_long["DATE"] = pd.to_datetime(zillow_long["DATE"], errors="coerce")
zillow_long["ZHVI"] = pd.to_numeric(zillow_long["ZHVI"], errors="coerce")
zillow_long = zillow_long.dropna(subset=["DATE", "ZHVI"])

metro_data = (
    zillow_long.groupby("DATE", as_index=False)["ZHVI"]
    .mean()
    .rename(columns={"ZHVI": "Metro_Mean_ZHVI"})
    .sort_values("DATE")
)

metro_data["ZHVI_YoY_Growth_Pct"] = (
    metro_data["Metro_Mean_ZHVI"].pct_change(12, fill_method=None) * 100
)

metro_data["Previous_Month_ZHVI"] = metro_data["Metro_Mean_ZHVI"].shift(1)
metro_data["Previous_Growth"] = metro_data["ZHVI_YoY_Growth_Pct"].shift(1)

fred["DATE"] = pd.to_datetime(fred["DATE"], errors="coerce")
metro_data["YEAR_MONTH"] = metro_data["DATE"].dt.to_period("M")
fred["YEAR_MONTH"] = fred["DATE"].dt.to_period("M")

data = pd.merge(
    metro_data,
    fred.drop(columns=["DATE"]),
    on="YEAR_MONTH",
    how="inner"
)

data["DATE"] = data["YEAR_MONTH"].dt.to_timestamp()
data = data.drop(columns=["YEAR_MONTH"])
data = data.dropna().sort_values("DATE").reset_index(drop=True)

print("\nFinal Data Statistics")
print(data.describe().round(2))
print("\nFinal records:", len(data))


# Outlier Check
outlier_columns = [
    "Mortgage_Rate",
    "Unemployment_Rate",
    "CPI",
    "Previous_Month_ZHVI",
    "Previous_Growth",
    "ZHVI_YoY_Growth_Pct"
]

print("\nOutlier Check")

for column in outlier_columns:
    Q1 = data[column].quantile(0.25)
    Q3 = data[column].quantile(0.75)
    IQR = Q3 - Q1

    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    outliers = data[
        (data[column] < lower) |
        (data[column] > upper)
    ]

    print(column, "Outliers:", len(outliers))


# Features and Target
features = [
    "Mortgage_Rate",
    "Unemployment_Rate",
    "CPI",
    "Previous_Month_ZHVI",
    "Previous_Growth"
]

target = "ZHVI_YoY_Growth_Pct"

X = data[features]
y = data[target]

print("\nFeatures:", features)
print("Target:", target)

print("\nFeature Correlation")
print(data[features].corr().round(2))


# Training and Testing
split_point = int(len(data) * 0.80)

X_train = X.iloc[:split_point]
X_test = X.iloc[split_point:]
y_train = y.iloc[:split_point]
y_test = y.iloc[split_point:]

train_dates = data["DATE"].iloc[:split_point]
test_dates = data["DATE"].iloc[split_point:]

print("\nTraining records:", len(X_train))
print("Test records:", len(X_test))
print("Training period:", train_dates.iloc[0], "to", train_dates.iloc[-1])
print("Test period:", test_dates.iloc[0], "to", test_dates.iloc[-1])

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)


# Build and Train Models
linear_model = LinearRegression()

forest_model = RandomForestRegressor(
    n_estimators=100,
    max_depth=3,
    min_samples_leaf=5,
    random_state=42
)

linear_model.fit(X_train_scaled, y_train)
forest_model.fit(X_train, y_train)


# Test Models
linear_train_predictions = linear_model.predict(X_train_scaled)
linear_test_predictions = linear_model.predict(X_test_scaled)

forest_train_predictions = forest_model.predict(X_train)
forest_test_predictions = forest_model.predict(X_test)


# Performance
def calculate_metrics(actual, predicted):
    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))
    r2 = r2_score(actual, predicted)
    return mae, rmse, r2


linear_train = calculate_metrics(y_train, linear_train_predictions)
linear_test = calculate_metrics(y_test, linear_test_predictions)
forest_train = calculate_metrics(y_train, forest_train_predictions)
forest_test = calculate_metrics(y_test, forest_test_predictions)

performance = pd.DataFrame({
    "Model": [
        "Linear Regression",
        "Linear Regression",
        "Random Forest",
        "Random Forest"
    ],
    "Dataset": ["Training", "Test", "Training", "Test"],
    "MAE": [
        linear_train[0],
        linear_test[0],
        forest_train[0],
        forest_test[0]
    ],
    "RMSE": [
        linear_train[1],
        linear_test[1],
        forest_train[1],
        forest_test[1]
    ],
    "R2": [
        linear_train[2],
        linear_test[2],
        forest_train[2],
        forest_test[2]
    ]
})

print("\nModel Performance")
print(performance.round(4))


# Cross Validation
tscv = TimeSeriesSplit(n_splits=5)

linear_cv = cross_val_score(
    LinearRegression(),
    X,
    y,
    cv=tscv,
    scoring="r2"
)

forest_cv = cross_val_score(
    RandomForestRegressor(
        n_estimators=100,
        max_depth=3,
        min_samples_leaf=5,
        random_state=42
    ),
    X,
    y,
    cv=tscv,
    scoring="r2"
)

cv_results = pd.DataFrame({
    "Model": ["Linear Regression", "Random Forest"],
    "Fold 1": [linear_cv[0], forest_cv[0]],
    "Fold 2": [linear_cv[1], forest_cv[1]],
    "Fold 3": [linear_cv[2], forest_cv[2]],
    "Fold 4": [linear_cv[3], forest_cv[3]],
    "Fold 5": [linear_cv[4], forest_cv[4]],
    "Average R2": [linear_cv.mean(), forest_cv.mean()]
})

print("\nCross-Validation Results")
print(cv_results.round(4))


# Sample Predictions
test_results = pd.DataFrame({
    "DATE": test_dates.to_numpy(),
    "Expected_Growth": y_test.to_numpy(),
    "Linear_Prediction": linear_test_predictions,
    "Random_Forest_Prediction": forest_test_predictions
})

sample_results = pd.concat(
    [X_test.reset_index(drop=True), test_results.reset_index(drop=True)],
    axis=1
)

print("\nSample Inputs, Expected Outputs, and Predictions")
print(sample_results.head(10).round(3))


# Future Prediction
latest_zhvi = data["Metro_Mean_ZHVI"].iloc[-1]
latest_growth = data["ZHVI_YoY_Growth_Pct"].iloc[-1]

new_record = pd.DataFrame({
    "Mortgage_Rate": [6.50],
    "Unemployment_Rate": [4.20],
    "CPI": [334.50],
    "Previous_Month_ZHVI": [latest_zhvi],
    "Previous_Growth": [latest_growth]
})

new_record_scaled = scaler.transform(new_record)

linear_future = linear_model.predict(new_record_scaled)
forest_future = forest_model.predict(new_record)

print("\nNew Unseen Record")
print(new_record.round(3))
print("\nLinear Regression Prediction:", round(linear_future[0], 3), "%")
print("Random Forest Prediction:", round(forest_future[0], 3), "%")


# Economic Correlation Matrix
economic_variables = [
    "Mortgage_Rate",
    "Unemployment_Rate",
    "CPI"
]

correlation_matrix = data[economic_variables].corr()

fig, ax = plt.subplots(figsize=(8, 6))

image = ax.imshow(
    correlation_matrix,
    vmin=-1,
    vmax=1
)

labels = [
    "Mortgage Rate",
    "Unemployment Rate",
    "CPI"
]

ax.set_xticks(range(len(labels)))
ax.set_yticks(range(len(labels)))
ax.set_xticklabels(labels)
ax.set_yticklabels(labels)

for i in range(len(labels)):
    for j in range(len(labels)):
        ax.text(
            j,
            i,
            f"{correlation_matrix.iloc[i, j]:.2f}",
            ha="center",
            va="center"
        )

ax.set_title("Cross-Correlation Matrix of Economic Variables")
plt.colorbar(image, label="Correlation")
plt.tight_layout()
plt.savefig("Economic_Correlation_Matrix.png", dpi=300, bbox_inches="tight")
plt.show()


# Feature Importance
linear_importance = pd.DataFrame({
    "Feature": features,
    "Importance": abs(linear_model.coef_)
}).sort_values("Importance", ascending=False).reset_index(drop=True)

linear_importance["Rank"] = range(1, len(linear_importance) + 1)

forest_importance = pd.DataFrame({
    "Feature": features,
    "Importance": forest_model.feature_importances_
}).sort_values("Importance", ascending=False).reset_index(drop=True)

forest_importance["Rank"] = range(1, len(forest_importance) + 1)

print("\nLinear Regression Feature Importance")
print(linear_importance)

print("\nRandom Forest Feature Importance")
print(forest_importance)

plt.figure(figsize=(8, 5))
plt.barh(linear_importance["Feature"], linear_importance["Importance"])
plt.xlabel("Importance")
plt.title("Linear Regression Feature Importance")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig("Linear_Regression_Feature_Importance.png", dpi=300, bbox_inches="tight")
plt.show()

plt.figure(figsize=(8, 5))
plt.barh(forest_importance["Feature"], forest_importance["Importance"])
plt.xlabel("Importance")
plt.title("Random Forest Feature Importance")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig("Random_Forest_Feature_Importance.png", dpi=300, bbox_inches="tight")
plt.show()


# Model Comparison Table
comparison_data = [
    ["Linear Regression", "0.6248", "0.7179", "0.8646"],
    ["Random Forest", "1.0715", "1.3007", "0.5555"]
]

columns = ["Model", "MAE", "RMSE", "R²"]

fig, ax = plt.subplots(figsize=(8, 2.5))
ax.axis("off")

table = ax.table(
    cellText=comparison_data,
    colLabels=columns,
    cellLoc="center",
    loc="center"
)

table.auto_set_font_size(False)
table.set_fontsize(12)
table.scale(1, 1.8)

plt.title("Model Performance Comparison", fontsize=14, pad=15)
plt.tight_layout()
plt.savefig("Model_Performance_Table.png", dpi=300, bbox_inches="tight")
plt.show()