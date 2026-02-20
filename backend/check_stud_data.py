import pandas as pd
import os

file_path = r"C:\Users\Moorthy\Desktop\stud.xlsx"

try:
    df = pd.read_excel(file_path)
    print(f"Columns: {df.columns.tolist()}")
    print("\nFirst 10 rows of data:")
    # Select specific columns to see if they align well
    cols = ['REG NO', 'NAME', 'AADHAR NO:', 'MAIL ID:']
    if all(c in df.columns for c in cols):
        print(df[cols].head(10).to_string())
    else:
        print(df.head(10).to_string())
except Exception as e:
    print(f"Error: {e}")
