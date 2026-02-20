import os
import django
import pandas as pd
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sgrp.settings')
django.setup()

from users.models import User
from tenants.models import UniversityTenant

def import_students(file_path):
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return

    try:
        # Read as string to avoid scientific notation
        df = pd.read_excel(file_path, dtype={'REG NO': str, 'AADHAR NO:': str})
        
        # Get default tenant for students
        tenant = UniversityTenant.objects.first()
        if not tenant:
            tenant = UniversityTenant.objects.create(name="Main University", domain="main.edu")

        count = 0
        for index, row in df.iterrows():
            reg_no = str(row['REG NO']).strip()
            name = str(row['NAME']).strip()
            aadhar = str(row['AADHAR NO:']).strip()
            email = str(row['MAIL ID:']).strip() if pd.notna(row['MAIL ID:']) else ""

            if reg_no == "nan" or not reg_no:
                continue

            # Skip header or invalid rows
            if not reg_no.isdigit() and len(reg_no) < 5:
                continue

            # Last 4 digits of Aadhar (handling float conversion artifacts if any)
            # Remove decimals if any
            if '.' in aadhar:
                aadhar = aadhar.split('.')[0]
            
            password = aadhar[-4:] if len(aadhar) >= 4 else "1234"

            # Create or update user
            user, created = User.objects.update_or_create(
                username=reg_no,
                defaults={
                    'email': email,
                    'first_name': name[:150], # AbstractUser has max_length 150 for first_name
                    'role': 'student',
                    'tenant': tenant,
                    'department': 'ECE', # Assuming ECE based on file names
                    'student_id': reg_no
                }
            )
            
            if created or password:
                user.set_password(password)
                user.save()
                count += 1
                if created:
                    print(f"Created student: {reg_no} ({name})")
                else:
                    print(f"Updated student: {reg_no} ({name})")

        print(f"\nSuccessfully processed {count} students.")

    except Exception as e:
        print(f"Error during import: {e}")

if __name__ == "__main__":
    file_path = r"C:\Users\Moorthy\Desktop\stud.xlsx"
    import_students(file_path)
