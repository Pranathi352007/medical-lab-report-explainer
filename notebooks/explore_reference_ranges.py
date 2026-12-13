
import pandas as pd

file_path = "data/cbc_dataset/lab_printed_hb_reference_ranges.csv"

df = pd.read_csv(file_path)

print("Reference ranges loaded successfully!")

print("\nFirst 10 records:")
print(df.head(10).to_string(index=False))

print("\nColumn names:")
print(df.columns.tolist())

print("\nDataset shape:")
print(df.shape)

print("\nData types:")
print(df.dtypes)
