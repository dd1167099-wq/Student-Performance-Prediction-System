import pandas as pd
import matplotlib.pyplot as plt

# Load Dataset
data = pd.read_csv("data/student_data.csv")

# Count Pass / Fail
pass_count = len(data[data["Final_Score"] >= 40])
fail_count = len(data[data["Final_Score"] < 40])

labels = ["Pass", "Fail"]
sizes = [pass_count, fail_count]
colors = ["green", "red"]

plt.figure(figsize=(6,6))

plt.pie(
    sizes,
    labels=labels,
    colors=colors,
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Student Pass vs Fail")

plt.savefig("static/pie_chart.png")

plt.close()

print("Pie Chart Saved Successfully")