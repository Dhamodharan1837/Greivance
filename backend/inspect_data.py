import pandas as pd
import sys

file_path = r"C:\Users\Moorthy\Downloads\Scholarship (Responses).xlsx"

try:
    df = pd.read_excel(file_path, nrows=10)
    print("Columns found in Excel:")
    print(df.columns.tolist())
    print("\nFull Data:")
    print(df.to_string())
except Exception as e:
    print(f"Error reading file: {e}")
    sys.exit(1)
