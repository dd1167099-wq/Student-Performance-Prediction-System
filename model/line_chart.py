import pandas as pd
import matplotlib.pyplot as plt

# Load Dataset
data = pd.read_csv("data/student_data.csv")

# Student Number
x = range(1, len(data) + 1)

# Final Scores
y = data["Final_Score"]

# Create Line Chart
plt.figure(figsize=(12,6))

plt.plot(
    x,
    y,
    marker="o",
    linewidth=2,
    color="blue"
)

plt.title("Student Final Score Trend")

plt.xlabel("Student Number")

plt.ylabel("Final Score")

plt.grid(True)

plt.tight_layout()

# Save Graph
plt.savefig("static/line_chart.png")

plt.close()

print("Line Chart Saved Successfully")