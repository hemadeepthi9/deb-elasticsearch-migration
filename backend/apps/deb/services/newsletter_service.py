"""
Newsletter Service

Provides newsletter rendering and dispatch functionality.
"""

import re
import logging
from datetime import date
from concurrent.futures import ThreadPoolExecutor, as_completed

from django.conf import settings
from django.template.loader import render_to_string

from backend.apps.mainsite.models.article_model import (
    NewsletterScheduleItem,
    News,
    Ebook,
)
from backend.apps.mainsite.models.job_opening_model import DEBJobOpening
from backend.apps.deb_user.models.deb_suscription_model import DebSubscription
from backend.apps.deb_user.services.mailer_service import MailerService

logger = logging.getLogger("django")

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


class NewsletterService:
    """
    Service for newsletter preview, test run, and bulk dispatch.
    """

    def __init__(self):
        self.mailer = MailerService()

    # ──────────────────────────────────────────────
    # Data Fetching
    # ──────────────────────────────────────────────

    def get_newsletter_items(self, scheduled_date=None, title_override=None):
        """
        Get NewsletterScheduleItem records for a given date.
        Returns (title, news_items, job_items) or None if nothing found.
        """
        if scheduled_date is None:
            scheduled_date = date.today()

        items = NewsletterScheduleItem.objects.filter(
            scheduled_date=scheduled_date,
        ).order_by("-entity_type","weight")

        if not items.exists():
            return None

        # Get title from first item
        title = title_override or items.first().title

        news_items = []
        job_items = []

        for item in items:
            # print('..........news.id...',item.entity_id)
            # print('..........news.entity_type...',item.entity_type)
            if item.entity_type == "news":
                try:
                    news_image = None
                    news_slug = None

                    news = News.objects.get(id=item.entity_id)
                    
                    news_image = getattr(news, "image", "")
                    news_slug = getattr(news, "slug", "")
                    
                    news_items.append({
                        "rank": item.weight,
                        "id": news.id,
                        "title": news.title,
                        "slug": f"{settings.BASE_URL}{news_slug}" if news_slug else "",
                        "short_description": getattr(news, "short_description", ""),
                        "image": f"{settings.IMAGE_BASE_PATH}{news_image}" if news_image else "",
                    })
                except News.DoesNotExist:
                    logger.warning(f"News id={item.entity_id} not found for newsletter")

            elif item.entity_type == "job":
                try:
                    job_location = None
                    
                    job = DEBJobOpening.objects.get(id=item.entity_id)

                    # print(job)
                    # print(job.location)
                    # print(job.location.loc_string)

                    job_location = job.location.loc_string if job.location else None

                    job_items.append({
                        "rank": item.weight,
                        "id": job.id,
                        "title": getattr(job, "title", ""),
                        "company_name": getattr(job, "company_name", ""),
                        "location": job_location if job_location else "",
                        "application_link": getattr(job, "application_link", ""),
                    })
                except DEBJobOpening.DoesNotExist:
                    logger.warning(f"Job id={item.entity_id} not found for newsletter")
                    continue

        return {
            "title": title,
            "news": sorted(news_items, key=lambda x: x["rank"]),
            "jobs": sorted(job_items, key=lambda x: x["rank"]),
        }

    def get_newsletter_items_from_payload(self, items_payload, title_override=None):
        """
        Get newsletter items from a provided list of dicts.
        payload example:
        [
            {"entity_type": "job", "content_id": 123, "weight": 1},
            {"entity_type": "news", "content_id": 456, "weight": 2}
        ]
        """
        news_items = []
        job_items = []
        
        # Default title since payload doesn't provide it
        title = title_override or "Newsletter Preview"

        for item in items_payload:
            entity_type = item.get("entity_type")
            content_id = item.get("content_id")
            weight = item.get("weight", 0)

            if entity_type == "news":
                try:
                    news = News.objects.get(id=content_id)
                    news_image = getattr(news, "image", "")
                    news_slug = getattr(news, "slug", "")
                    
                    news_items.append({
                        "rank": weight,
                        "id": news.id,
                        "title": news.title,
                        "slug": f"{settings.BASE_URL}{news_slug}" if news_slug else "",
                        "short_description": getattr(news, "short_description", ""),
                        "image": f"{settings.IMAGE_BASE_PATH}{news_image}" if news_image else "",
                    })
                except News.DoesNotExist:
                    logger.warning(f"News id={content_id} not found in payload")

            elif entity_type == "job":
                 try:
                    job = DEBJobOpening.objects.get(id=content_id)
                    job_location = job.location.loc_string if getattr(job, "location", "") else None

                    job_items.append({
                        "rank": weight,
                        "id": job.id,
                        "title": getattr(job, "title", ""),
                        "company_name": getattr(job, "company_name", ""),
                        "location": job_location if job_location else "",
                        "application_link": getattr(job, "application_link", ""),
                    })
                 except DEBJobOpening.DoesNotExist:
                    logger.warning(f"Job id={content_id} not found in payload")

        if not news_items and not job_items:
            return None

        return {
            "title": title,
            "news": sorted(news_items, key=lambda x: int(x["rank"])),
            "jobs": sorted(job_items, key=lambda x: int(x["rank"])),
        }

    # ──────────────────────────────────────────────
    # HTML Rendering
    # ──────────────────────────────────────────────

    def render_newsletter_html(self, title, news_list, jobs_list):
        """
        Render the newsletter email HTML using the custom template.
        Structure:
        - Rank 1 News: Featured Main Story (Image + Title + Desc)
        - Rank 2+ News: Quick Round-Up (Boxed)
        - Jobs: Job Openings list
        """
        # separate rank 1 from others
        main_news = news_list[0] if news_list else None
        other_news = news_list[1:] if len(news_list) > 1 else []

        context = {
            "title": title,
            "main_news": main_news,
            "other_news": other_news,
            "jobs_list": jobs_list,
            "BASE_URL": settings.BASE_URL,
        }

        # Render using Django template
        return render_to_string("deb/newsletter_email.html", context)

    # ──────────────────────────────────────────────
    # Email Dispatch
    # ──────────────────────────────────────────────

    def send_test_email(self, subject, html, recipient_emails):
        """
        Send test newsletter to specific email addresses.
        Prepends [TEST] to subject line.
        """
        test_subject = f"[TEST] {subject}"
        from_email = getattr(settings, "SERVER_EMAIL", "noreply@careers360.com")

        response = self.mailer.send_mail_from_mailer_service(
            subject=test_subject,
            html_content=html,
            text_content="Please view this email in an HTML-compatible client.",
            from_email=from_email,
            to=recipient_emails,
        )
        return response

    def send_bulk_newsletter(self, subject, html, subscriber_emails, batch_size=1000):
        """
        Send newsletter to all subscribers in batches.
        Returns dict with success/failure counts.
        """
        from_email = getattr(settings, "SERVER_EMAIL", "noreply@careers360.com")
        total = len(subscriber_emails)
        sent = 0
        failed = 0

        for i in range(0, total, batch_size):
            batch = subscriber_emails[i : i + batch_size]
            try:
                response = self.mailer.send_mail_from_mailer_service(
                    subject=subject,
                    html_content=html,
                    text_content="Please view this email in an HTML-compatible client.",
                    from_email=from_email,
                    to=[from_email],  # Use from_email as primary recipient
                    bcc=batch,  # All subscribers go in BCC for privacy
                )
                if response.status_code in (200, 202):
                    sent += len(batch)
                else:
                    failed += len(batch)
                    logger.error(
                        f"Newsletter batch {i // batch_size + 1} failed: "
                        f"status={response.status_code}"
                    )
            except Exception as e:
                failed += len(batch)
                logger.error(f"Newsletter batch {i // batch_size + 1} exception: {e}")

        return {"total": total, "sent": sent, "failed": failed}

    def get_active_subscriber_count(self):
        """
        Fetch active subscriber count.
        """
        return DebSubscription.objects.filter(subscription_status=1).count()

    def iter_active_subscriber_batches(self, batch_size=1000):
        """
        Yield active subscriber emails in batches without loading all in memory.
        """
        qs = DebSubscription.objects.filter(subscription_status=1).values_list(
            "user_email", flat=True
        )
        batch = []
        for email in qs.iterator(chunk_size=batch_size):
            if not email:
                continue
            batch.append(email)
            if len(batch) >= batch_size:
                yield batch
                batch = []
        if batch:
            yield batch

    def send_bulk_newsletter_parallel(
        self,
        subject,
        html,
        subscriber_batches,
        max_workers=8,
    ):
        """
        Send newsletter batches concurrently.

        Args:
            subject: Email subject.
            html: Email html body.
            subscriber_batches: Iterable of email batches.
            max_workers: Number of concurrent sender workers.
        """
        from_email = getattr(settings, "SERVER_EMAIL", "noreply@careers360.com")
        sent = 0
        failed = 0
        total = 0

        def _send_batch(batch):
            # if settings.DEBUG:
            #     print("="*100)
            #     print(batch)
            #     batch += ["temojon409@newtrea.com",'sudhir.kumar@careers360.com']
            #     print(batch)
            #     print("+"*100)

            response = self.mailer.send_mail_from_mailer_service(
                subject=subject,
                html_content=html,
                text_content="Please view this email in an HTML-compatible client.",
                from_email=from_email,
                to=[from_email],
                bcc=batch,
            )
            return response.status_code, len(batch)

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            for batch in subscriber_batches:
                batch_len = len(batch)
                total += batch_len
                future = executor.submit(_send_batch, batch)
                futures[future] = batch_len

            for idx, future in enumerate(as_completed(futures.keys()), start=1):
                try:
                    status_code, batch_size = future.result()
                    if status_code in (200, 202):
                        sent += batch_size
                    else:
                        failed += batch_size
                        logger.error(
                            "Newsletter parallel batch %s failed: status=%s",
                            idx,
                            status_code,
                        )
                except Exception as e:
                    logger.error("Newsletter parallel batch %s exception: %s", idx, e)
                    failed += futures.get(future, 0)

        return {"total": total, "sent": sent, "failed": failed}

    # ──────────────────────────────────────────────
    # Validation
    # ──────────────────────────────────────────────

    @staticmethod
    def validate_emails(email_string):
        """
        Validate comma-separated email addresses.
        Returns (valid_emails_list, error_message).
        """
        if not email_string or not email_string.strip():
            return None, "Email addresses are required."

        emails = [e.strip() for e in email_string.split(",") if e.strip()]

        if not emails:
            return None, "No valid email addresses provided."

        invalid = [e for e in emails if not EMAIL_REGEX.match(e)]
        if invalid:
            return None, f"Invalid email addresses: {', '.join(invalid)}"

        return emails, None

    def get_active_subscribers(self):
        """
        Fetch all active subscribers' email addresses.
        """
        return list(
            DebSubscription.objects.filter(
                subscription_status=1
            ).values_list("user_email", flat=True)
        )
