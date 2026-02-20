import pandas as pd
import sys
import os

files = [
    r"C:\Users\Moorthy\Desktop\stud.xlsx",
    r"C:\Users\Moorthy\Downloads\Student(1).xlsx",
    r"C:\Users\Moorthy\Downloads\3rd Sem results-ECE A.xlsx",
    r"C:\Users\Moorthy\Downloads\Scholarship (Responses).xlsx",
    r"C:\Users\Moorthy\Downloads\Sem 3 Exam feesECE A.xlsx"
]

for file_path in files:
    if not os.path.exists(file_path):
        print(f"Skipping {file_path} (does not exist)")
        continue
    
    print(f"\n--- Inspecting {file_path} ---")
    try:
        xl = pd.ExcelFile(file_path)
        print(f"Sheets: {xl.sheet_names}")
        for sheet in xl.sheet_names:
            df = xl.parse(sheet, nrows=5)
            print(f"  Sheet '{sheet}' Columns: {df.columns.tolist()}")
            # Print sample to see if data is actually there
            if not df.empty:
                 print(f"  Sample row: {df.iloc[0].to_dict()}")
    except Exception as e:
        print(f"  Error reading {file_path}: {e}")
