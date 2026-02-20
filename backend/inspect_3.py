import pandas as pd
import os

files = [
    r"C:\Users\Moorthy\Downloads\Sem 3 Exam feesECE A.xlsx",
    r"C:\Users\Moorthy\Downloads\Untitled form (Responses).xlsx",
    r"C:\Users\Moorthy\Downloads\Scholarship (Responses) (1).xlsx"
]

for f in files:
    if not os.path.exists(f): continue
    print(f"\n--- {f} ---")
    try:
        df = pd.read_excel(f, nrows=5)
        print(f"Columns: {df.columns.tolist()}")
        print(df.head())
    except Exception as e:
        print(f"Error: {e}")
