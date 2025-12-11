import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor
import joblib

df = pd.read_csv("trip_data.csv")
print("Rows loaded:", len(df))
print(df.head())

if len(df) == 0:
    raise ValueError("trip_data.csv is empty. Run generate_trip_data.py first.")

X = df.drop("total_cost", axis=1)
y = df["total_cost"]

cat_cols = ["origin", "destination", "season",
            "accommodation_type", "activity_level", "daily_meal_style"]
num_cols = ["trip_duration_days", "num_travelers",
            "base_flight_cost", "base_hotel_per_night"]

preprocess = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ("num", "passthrough", num_cols),
    ]
)

model = XGBRegressor(
    n_estimators=200,
    learning_rate=0.05,
    max_depth=4,
    subsample=0.9,
    colsample_bytree=0.9,
    random_state=42,
)

pipeline = Pipeline([
    ("preprocess", preprocess),
    ("model", model),
])

test_size = 0.2 if len(df) > 5 else 0.3
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=test_size, random_state=42
)

print("Train samples:", len(X_train), "Test samples:", len(X_test))

pipeline.fit(X_train, y_train)

print("Train score:", pipeline.score(X_train, y_train))
print("Test score:", pipeline.score(X_test, y_test))

joblib.dump(pipeline, "trip_cost_model.pkl")
print("Model saved as trip_cost_model.pkl")
