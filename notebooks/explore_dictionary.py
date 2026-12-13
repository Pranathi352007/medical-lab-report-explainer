
import pandas as pd

file_path = "data/cbc_dataset/data_dictionary.csv"

df = pd.read_csv(file_path)

print("Data dictionary loaded successfully!")

print("\nFirst 10 rows:")
print(df.head(49).to_string(index=False))

print("\nColumn names:")
print(df.columns.tolist())

print("\nDataset shape:")
print(df.shape)
