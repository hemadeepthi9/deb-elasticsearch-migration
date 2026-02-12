"""
Manual runner for DEB daily newsletter dispatch.

Usage examples:
1. Normal bulk dispatch (all active subscribers):
   python3 manage.py dispatch_daily_newsletter

2. Test send to specific email(s) only:
   python3 manage.py dispatch_daily_newsletter --test-email qa@example.com
   python3 manage.py dispatch_daily_newsletter --test-email a@x.com,b@y.com
   python3 manage.py dispatch_daily_newsletter --test-email a@x.com --test-email b@y.com
   python3 manage.py dispatch_daily_newsletter --test-email qa@example.com --force

3. Force run for a specific date (YYYY-MM-DD), even if status is not Scheduled:
   python3 manage.py dispatch_daily_newsletter --scheduled-date 2026-02-11 --force

4. Override throughput tuning for bulk sends:
   python3 manage.py dispatch_daily_newsletter --batch-size 1200 --max-workers 12

5. Queue in Celery worker instead of running in current process:
   python3 manage.py dispatch_daily_newsletter --queue
"""

import json
from datetime import date

from django.core.management.base import BaseCommand, CommandError

from backend.apps.deb.tasks.newsletter_tasks import dispatch_daily_newsletter


class Command(BaseCommand):
    help = (
        "Dispatch DEB daily newsletter (bulk or test mode). "
        "Use --test-email to send only to specified recipient(s)."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--scheduled-date",
            type=str,
            default=None,
            help="Scheduled date in YYYY-MM-DD format (default: today).",
        )
        parser.add_argument(
            "--test-email",
            action="append",
            default=[],
            help=(
                "Send only to these emails (comma-separated or repeat option). "
                "Example: --test-email qa@example.com"
            ),
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Bypass status guardrails (Draft/Sent/Sending) and force execution.",
        )
        parser.add_argument(
            "--batch-size",
            type=int,
            default=None,
            help="Override batch size for bulk send (default from settings or 1000).",
        )
        parser.add_argument(
            "--max-workers",
            type=int,
            default=None,
            help="Override parallel workers for bulk send (default from settings or 8).",
        )
        parser.add_argument(
            "--queue",
            action="store_true",
            help="Queue task in Celery instead of executing immediately.",
        )

    @staticmethod
    def _parse_test_emails(raw_values):
        emails = []
        for value in raw_values or []:
            emails.extend([email.strip() for email in str(value).split(",") if email.strip()])
        return emails

    def handle(self, *args, **options):
        scheduled_date = options.get("scheduled_date")
        test_emails = self._parse_test_emails(options.get("test_email"))
        force = bool(options.get("force"))
        batch_size = options.get("batch_size")
        max_workers = options.get("max_workers")
        queue = bool(options.get("queue"))

        if scheduled_date:
            try:
                date.fromisoformat(scheduled_date)
            except ValueError as exc:
                raise CommandError(
                    "Invalid --scheduled-date. Expected YYYY-MM-DD."
                ) from exc

        if batch_size is not None and batch_size <= 0:
            raise CommandError("--batch-size must be a positive integer.")

        if max_workers is not None and max_workers <= 0:
            raise CommandError("--max-workers must be a positive integer.")

        task_kwargs = {
            "scheduled_date": scheduled_date,
            "test_emails": test_emails or None,
            "force": force,
            "batch_size": batch_size,
            "max_workers": max_workers,
        }

        # Drop None values to keep task payload minimal.
        task_kwargs = {key: value for key, value in task_kwargs.items() if value is not None}

        if queue:
            async_result = dispatch_daily_newsletter.delay(**task_kwargs)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Queued task_id={async_result.id} payload={json.dumps(task_kwargs)}"
                )
            )
            return

        result = dispatch_daily_newsletter.apply(kwargs=task_kwargs, throw=True).result
        self.stdout.write(
            self.style.SUCCESS(f"Dispatch result: {json.dumps(result, default=str)}")
        )
