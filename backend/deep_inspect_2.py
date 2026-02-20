import pandas as pd
import os

files = [
    r"C:\Users\Moorthy\Desktop\stud.xlsx",
    r"C:\Users\Moorthy\Downloads\Student(1).xlsx",
    r"C:\Users\Moorthy\Downloads\3rd Sem results-ECE A.xlsx",
    r"C:\Users\Moorthy\Downloads\Scholarship (Responses).xlsx"
]

for f in files:
    if not os.path.exists(f): continue
    print(f"\n--- {f} ---")
    try:
        # Try reading without header first to see raw data
        df = pd.read_excel(f, header=None, nrows=10)
        print("Raw First 5 rows (no header):")
        print(df.to_string())
        
        # Try default
        df_def = pd.read_excel(f, nrows=5)
        print("\nDefault Columns:")
        print(df_def.columns.tolist())
    except Exception as e:
        print(f"Error: {e}")
