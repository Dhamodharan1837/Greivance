import os
import django
from django.db.models import Count

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sgrp.settings')
django.setup()

from grievances.models import Grievance
from django.contrib.auth import get_user_model
User = get_user_model()

def debug_dashboard_query():
    print("Debugging Dashboard Aggregation Query...")
    user = User.objects.filter(role='student').first()
    if not user:
        print("No student user found.")
        return

    grievances = Grievance.objects.filter(student=user)
    print(f"Total grievances for {user.username}: {grievances.count()}")
    
    try:
        # Testing the current logic
        by_status_qs = grievances.values_list('status').annotate(c=Count('id')).values_list('status', 'c')
        print(f"Query Result: {list(by_status_qs)}")
        by_status = dict(by_status_qs)
        print(f"Dict Result: {by_status}")
    except Exception as e:
        print(f"ERROR in current logic: {e}")

    try:
        # Testing improved logic
        by_status_improved_qs = grievances.values('status').annotate(c=Count('id')).values_list('status', 'c')
        print(f"Improved Query Result: {list(by_status_improved_qs)}")
        by_status_improved = dict(by_status_improved_qs)
        print(f"Improved Dict Result: {by_status_improved}")
    except Exception as e:
        print(f"ERROR in improved logic: {e}")

if __name__ == "__main__":
    debug_dashboard_query()
