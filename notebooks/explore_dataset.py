import pandas as pd
file_path="data/cbc_dataset/cbc_reports_bangladesh_deidentified.csv"
df=pd.read_csv(file_path)
print("Dataset loaded successfully!")
print(df.isnull().sum())
print(df.dtypes)
print(df.describe())
df.info()
# print("\nFirst 5 records:")
# print(df.head())

# print("\nDataset shape:")
# print(df.shape)

# print("\nColumn names:")
# print(df.columns.tolist())