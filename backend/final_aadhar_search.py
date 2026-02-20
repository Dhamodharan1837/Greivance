import pandas as pd
import os
import glob

search_dirs = [
    r"C:\Users\Moorthy\Desktop",
    r"C:\Users\Moorthy\Downloads"
]

all_files = []
for d in search_dirs:
    all_files.extend(glob.glob(os.path.join(d, "*.xlsx")))

found = False
for f in all_files:
    try:
        xl = pd.ExcelFile(f)
        for sheet in xl.sheet_names:
            df = xl.parse(sheet, nrows=20) # Only check first 20 rows to avoid memory issues
            # Check column names
            if any("aadhar" in str(col).lower() for col in df.columns):
                print(f"FOUND 'Aadhar' in columns of {f} [Sheet: {sheet}]")
                print(f"Columns: {df.columns.tolist()}")
                found = True
            # Check first 5 rows content
            for index, row in df.head(5).iterrows():
                if any("aadhar" in str(val).lower() for val in row.values):
                     print(f"FOUND 'Aadhar' in content of {f} [Sheet: {sheet}, Row: {index}]")
                     found = True
    except Exception as e:
        # print(f"Error reading {f}: {e}")
        pass

if not found:
    print("No 'Aadhar' string found in any of the searched Excel files (first 20 rows).")
