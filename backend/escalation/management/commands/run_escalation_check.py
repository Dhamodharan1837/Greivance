"""
Management command: run_escalation_check
Usage: python manage.py run_escalation_check
Schedule with cron or Windows Task Scheduler.
"""
from django.core.management.base import BaseCommand
from escalation.engine import run_sla_escalation_check


class Command(BaseCommand):
    help = 'Check all grievances for SLA breaches and escalate as needed.'

    def handle(self, *args, **options):
        count = run_sla_escalation_check()
        self.stdout.write(
            self.style.SUCCESS(f'Escalation check complete. {count} grievances escalated.')
        )
