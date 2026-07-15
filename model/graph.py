import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor

# Load Dataset
data = pd.read_csv("data/student_data.csv")

# Features
X = data[[
    "Hours_Studied",
    "Attendance",
    "Previous_Score"
]]

# Target
y = data["Final_Score"]

# Train Test Split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# Model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Prediction
y_pred = model.predict(X_test)

# Graph
plt.figure(figsize=(8,6))

plt.scatter(
    y_test,
    y_pred,
    color="blue"
)

plt.plot(
    [y.min(), y.max()],
    [y.min(), y.max()],
    color="red",
    linewidth=2
)

plt.title("Actual vs Predicted")

plt.xlabel("Actual Score")

plt.ylabel("Predicted Score")

plt.tight_layout()

plt.savefig("static/actual_vs_predicted.png")

plt.close()

print("Graph Saved Successfully")