import pandas as pd

import matplotlib.pyplot as plt
import seaborn as sns
file_path = "data/cbc_dataset/cbc_reports_bangladesh_deidentified.csv"
df = pd.read_csv(file_path)
plt.figure(figsize=(14, 8))

sns.heatmap(
    df.isnull(),
    cbar=False,
    yticklabels=False
)

plt.title("Missing Values in CBC Dataset")
plt.xlabel("CBC Parameters")
plt.ylabel("Records")

plt.xticks(rotation=90)
plt.tight_layout()
plt.show()

missing_count = df.isnull().sum()
missing_percentage = (missing_count / len(df)) * 100

missing_summary = pd.DataFrame({
    "Missing_Count": missing_count,
    "Missing_Percentage": missing_percentage
})

missing_summary = missing_summary[
    missing_summary["Missing_Count"] > 0
].sort_values(by="Missing_Percentage", ascending=False)

print("MISSING VALUE ANALYSIS")
print(missing_summary.to_string())

print("\nTotal missing values:", missing_count.sum())
print("Total columns:", len(df.columns))
print("Total records:", len(df))