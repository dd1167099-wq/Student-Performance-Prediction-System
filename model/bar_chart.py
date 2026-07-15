import pandas as pd
import matplotlib.pyplot as plt

# Load Dataset
data = pd.read_csv("data/student_data.csv")

# First 20 Students
scores = data["Final_Score"].head(20)

labels = [f"S{i+1}" for i in range(len(scores))]

# Create Figure
plt.figure(figsize=(10,5))

plt.bar(
    labels,
    scores,
    color="royalblue"
)

plt.title("Student Final Scores")

plt.xlabel("Students")

plt.ylabel("Final Score")

plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()

# Save Graph
plt.savefig("static/prediction_bar_chart.png")

plt.close()

print("Bar Chart Saved Successfully")