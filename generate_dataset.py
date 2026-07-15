import pandas as pd
import random

# खाली List
data = []

# 1000 Students का Data बनाना
for i in range(1000):

    hours = random.randint(1, 10)
    attendance = random.randint(50, 100)
    previous_score = random.randint(40, 100)

    # Final Score Formula
    final_score = (
        0.4 * hours
        + 0.3 * attendance
        + 0.3 * previous_score
        + random.randint(-5, 5)
    )

    data.append([
        hours,
        attendance,
        previous_score,
        round(final_score, 2)
    ])

# DataFrame बनाना
df = pd.DataFrame(
    data,
    columns=[
        "Hours_Studied",
        "Attendance",
        "Previous_Score",
        "Final_Score"
    ]
)

# CSV Save करना
df.to_csv("data/student_data.csv", index=False)

print("1000 Students Dataset Created Successfully!")