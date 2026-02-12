"""
Newsletter Celery Tasks

Daily cron job for dispatching newsletters to active subscribers.
"""

import logging
from datetime import date

from celery import shared_task
from django.conf import settings
from django.utils import timezone

from backend.apps.mainsite.models.article_model import NewsletterScheduleItem
from backend.apps.deb.services.newsletter_service import NewsletterService

logger = logging.getLogger("django")


def _normalize_test_emails(test_emails):
    """
    Normalize test email input (string/list/tuple) to list[str].
    """
    if not test_emails:
        return []

    if isinstance(test_emails, str):
        return [email.strip() for email in test_emails.split(",") if email.strip()]

    normalized = []
    for value in test_emails:
        if not value:
            continue
        normalized.extend([email.strip() for email in str(value).split(",") if email.strip()])
    return normalized


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    max_retries=3,
    retry_backoff=True,
    retry_backoff_max=600,
    name="backend.apps.deb.tasks.newsletter_tasks.dispatch_daily_newsletter",
)
def dispatch_daily_newsletter(
    self,
    scheduled_date=None,
    test_emails=None,
    force=False,
    batch_size=None,
    max_workers=None,
):
    """
    Daily newsletter dispatch task.

    Runs at 8:00 AM IST via Celery Beat.

    Lifecycle:
    1. Query NewsletterScheduleItem for scheduled_date + status checks
    2. If none found → log and return
    3. If Draft → log warning and skip
    4. Update status → "Sending"
    5. Fetch active subscribers
    6. Render HTML
    7. Send in configurable parallel batches
    8. Update status → "Sent" (or "Failed" on error)
    """
    today = date.fromisoformat(scheduled_date) if scheduled_date else date.today()
    test_emails = _normalize_test_emails(test_emails)
    log_prefix = f"[Newsletter {today}]"

    logger.info(f"{log_prefix} Starting daily newsletter dispatch")
    start_time = timezone.now()

    # 1. Query for scheduled newsletters
    items = NewsletterScheduleItem.objects.filter(
        scheduled_date=today
    ).order_by("-updated_at")

    if not items.exists():
        logger.info(f"{log_prefix} No newsletter scheduled for today.")
        return {"status": "skipped", "reason": "No newsletter scheduled for today."}

    # print(items)

    # Check status of first item (representative of the group)
    first_item = items.first()
    current_status = first_item.status

    # print(first_item.status)
    if not force:
        if current_status == "draft":
            logger.warning(
                f"{log_prefix} Newsletter found but status is Draft. Not sent."
            )
            return {"status": "skipped", "reason": "Newsletter status is Draft."}

        if current_status == "sent":
            logger.info(f"{log_prefix} Newsletter already sent.")
            return {"status": "skipped", "reason": "Newsletter already sent."}

        if current_status == "sending":
            logger.warning(f"{log_prefix} Newsletter is currently being sent.")
            return {"status": "skipped", "reason": "Newsletter is currently being sent."}

        if current_status != "scheduled":
            logger.warning(
                f"{log_prefix} Unexpected newsletter status: {current_status}"
            )
            return {"status": "skipped", "reason": f"Unexpected status: {current_status}"}
    else:
        logger.warning(
            "%s Force mode enabled. Proceeding with status=%s.",
            log_prefix,
            current_status,
        )

    is_test_mode = bool(test_emails)

    if is_test_mode:
        valid_test_emails, validation_error = NewsletterService.validate_emails(
            ",".join(test_emails)
        )
        if validation_error:
            logger.warning("%s Invalid test emails: %s", log_prefix, validation_error)
            return {"status": "skipped", "reason": validation_error}
        test_emails = valid_test_emails

    if not is_test_mode:
        # 2. Update status to "Sending"
        items.update(status="Sending")
        logger.info(f"{log_prefix} Status updated to 'Sending'")

    try:
        # 3. Build newsletter content
        service = NewsletterService()
        data = service.get_newsletter_items(today)

        if data is None:
            if not is_test_mode:
                items.update(status="failed")
            logger.error(f"{log_prefix} Failed to fetch newsletter content")
            return {"status": "failed", "reason": "No content found"}

        # 4. Render HTML
        html = service.render_newsletter_html(
            title=data["title"],
            news_list=data["news"],
            jobs_list=data["jobs"],
        )
        # print(html)

        # if settings.DEBUG:
        #     from backend.apps.deb.tasks.html_helper import write_debug_html
        #     write_debug_html(html)

        if is_test_mode:
            response = service.send_test_email(
                subject=data["title"],
                html=html,
                recipient_emails=test_emails,
            )
            end_time = timezone.now()
            duration = (end_time - start_time).total_seconds()

            if response.status_code not in (200, 202):
                logger.error(
                    "%s Test send failed: status=%s", log_prefix, response.status_code
                )
                return {
                    "status": "failed",
                    "reason": f"Test mail failed with status {response.status_code}",
                    "subscribers": len(test_emails),
                    "sent": 0,
                    "failed": len(test_emails),
                    "duration_seconds": round(duration, 1),
                }

            logger.info(
                "%s Test send successful to %s recipient(s) in %.1fs",
                log_prefix,
                len(test_emails),
                duration,
            )
            return {
                "status": "sent",
                "mode": "test",
                "subscribers": len(test_emails),
                "sent": len(test_emails),
                "failed": 0,
                "duration_seconds": round(duration, 1),
            }

        # 5. Fetch active subscribers count
        subscriber_count = service.get_active_subscriber_count()

        if subscriber_count == 0:
            items.update(status="Sent", sent_at=timezone.now())
            logger.warning(f"{log_prefix} No active subscribers found")
            return {"status": "sent", "subscribers": 0}

        logger.info(f"{log_prefix} Sending to {subscriber_count} subscribers")

        batch_size = int(batch_size or getattr(settings, "NEWSLETTER_BULK_BATCH_SIZE", 1000))
        max_workers = int(max_workers or getattr(settings, "NEWSLETTER_BULK_MAX_WORKERS", 8))
        subscriber_batches = service.iter_active_subscriber_batches(batch_size=batch_size)


        # 6. Send in parallel batches for high-volume sends
        result = service.send_bulk_newsletter_parallel(
            subject=data["title"],
            html=html,
            subscriber_batches=subscriber_batches,
            max_workers=max_workers,
        )

        # 7. Update status
        end_time = timezone.now()
        duration = (end_time - start_time).total_seconds()

        if result["failed"] == 0:
            items.update(status="sent", sent_at=end_time)
            logger.info(
                f"{log_prefix} Successfully sent to {result['sent']}/{result['total']} "
                f"subscribers in {duration:.1f}s"
            )
        else:
            # Partial failure — still mark as sent but log errors
            items.update(status="sent", sent_at=end_time)
            logger.warning(
                f"{log_prefix} Partial delivery: sent={result['sent']}, "
                f"failed={result['failed']}, total={result['total']}, "
                f"duration={duration:.1f}s"
            )

        return {
            "status": "sent",
            "subscribers": result["total"],
            "sent": result["sent"],
            "failed": result["failed"],
            "duration_seconds": round(duration, 1),
        }

    except Exception as e:
        if not is_test_mode:
            items.update(status="Failed")
        logger.error(f"{log_prefix} Newsletter dispatch failed: {e}")
        raise  # Re-raise for Celery retry
