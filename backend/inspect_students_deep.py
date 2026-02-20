import pandas as pd
import os

file_path = r"C:\Users\Moorthy\Desktop\stud.xlsx"

if os.path.exists(file_path):
    print(f"--- Inspecting {file_path} ---")
    try:
        df = pd.read_excel(file_path)
        print(f"Shape: {df.shape}")
        print(f"Columns: {df.columns.tolist()}")
        print("\nFirst 5 rows:")
        print(df.head())
    except Exception as e:
        print(f"Error: {e}")
else:
    print(f"File not found: {file_path}")

file_2 = r"C:\Users\Moorthy\Downloads\Student(1).xlsx"
if os.path.exists(file_2):
    print(f"\n--- Inspecting {file_2} ---")
    try:
        df2 = pd.read_excel(file_2)
        print(f"Shape: {df2.shape}")
        print(f"Columns: {df2.columns.tolist()}")
        print("\nFirst 5 rows:")
        print(df2.head())
    except Exception as e:
        print(f"Error: {e}")
