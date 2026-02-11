import random
from datetime import timedelta
from uuid import uuid4

from django.core.management.base import BaseCommand
from django.utils import timezone

from backend.apps.mainsite.models.job_opening_model import (
    CareerWorkAttributeMaster,
    Company,
    DEBJobOpening,
    Jobs,
    Location,
)


class Command(BaseCommand):
    help = "Seed DEBJobOpening with random test data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--count",
            type=int,
            default=400,
            help="Number of random rows to insert (default: 400).",
        )
        parser.add_argument(
            "--batch-size",
            type=int,
            default=200,
            help="bulk_create batch size (default: 200).",
        )
        parser.add_argument(
            "--created-by",
            type=int,
            default=1,
            help="created_by/updated_by value (default: 1).",
        )
        parser.add_argument(
            "--published-only",
            action="store_true",
            help="Set all rows to published status.",
        )

    def handle(self, *args, **options):
        count = max(0, int(options["count"]))
        batch_size = max(1, int(options["batch_size"]))
        created_by = int(options["created_by"])
        force_published = bool(options["published_only"])

        if count == 0:
            self.stdout.write(self.style.WARNING("Nothing to insert: --count is 0"))
            return

        company_ids = list(Company.objects.values_list("id", flat=True))
        job_profile_ids = list(Jobs.objects.values_list("id", flat=True))
        location_ids = list(Location.objects.values_list("id", flat=True))
        designation_ids = list(
            CareerWorkAttributeMaster.objects.values_list("id", flat=True)
        )

        if not company_ids:
            self.stdout.write(
                self.style.WARNING("No companies found; `company` will be NULL.")
            )
        if not job_profile_ids:
            self.stdout.write(
                self.style.WARNING("No job profiles found; `job_profile` will be NULL.")
            )
        if not location_ids:
            self.stdout.write(
                self.style.WARNING("No locations found; `location` will be NULL.")
            )
        if not designation_ids:
            self.stdout.write(
                self.style.WARNING("No designations found; `designation` will be NULL.")
            )

        now = timezone.now()
        job_type_values = [choice[0] for choice in DEBJobOpening.JOB_TYPE_CHOICES]
        status_values = [DEBJobOpening.JOB_STATUS_PUBLISHED]
        if not force_published:
            status_values.extend(
                [
                    DEBJobOpening.JOB_STATUS_UNPUBLISHED,
                    DEBJobOpening.JOB_STATUS_PUBLISHED,
                    DEBJobOpening.JOB_STATUS_PUBLISHED,
                ]
            )

        description_templates = [
            "We are hiring for an exciting role in the education sector.",
            "Join our team to build impactful products for learners.",
            "Looking for a motivated candidate with strong problem-solving skills.",
            "Candidate should be comfortable working in a fast-paced environment.",
            "Opportunity to work on high-impact projects with cross-functional teams.",
        ]

        rows = []
        for i in range(count):
            post_date = (now - timedelta(days=random.randint(0, 60))).date()
            end_date = post_date + timedelta(days=random.randint(15, 120))

            rows.append(
                DEBJobOpening(
                    company_id=random.choice(company_ids) if company_ids else None,
                    job_profile_id=(
                        random.choice(job_profile_ids) if job_profile_ids else None
                    ),
                    designation_id=(
                        random.choice(designation_ids) if designation_ids else None
                    ),
                    location_id=random.choice(location_ids) if location_ids else None,
                    job_type=random.choice(job_type_values),
                    post_date=post_date,
                    end_date=end_date,
                    description=random.choice(description_templates),
                    application_link=f"https://careers.example.com/jobs/{uuid4().hex}",
                    weight=random.randint(1, 500),
                    status=random.choice(status_values),
                    created_by=created_by,
                    updated_by=created_by,
                )
            )

            if (i + 1) % 100 == 0:
                self.stdout.write(f"Prepared {i + 1}/{count} rows...")

        DEBJobOpening.objects.bulk_create(rows, batch_size=batch_size)

        self.stdout.write(
            self.style.SUCCESS(
                f"Inserted {count} random records into `{DEBJobOpening._meta.db_table}`."
            )
        )
