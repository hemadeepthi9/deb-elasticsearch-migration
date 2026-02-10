import logging
from django.db.models import F
from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from django.db import transaction
from django.core.exceptions import ValidationError

from backend.apps.deb_user.validators.email_validator import validate_email
from backend.apps.deb_user.models.deb_suscription_model import DebSubscription
from backend.apps.deb_user.services.subscription_service import SubscriptionService
from backend.apps.deb_user.models.deb_user_refferal_model import DebUserRefferal

logger = logging.getLogger(__name__)


@transaction.atomic
def process_referrals(referral_email, referred_emails):
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    recent_block_date = now - timedelta(
        days=settings.REFERRAL_RECENT_DAYS_BLOCK
    )

    referral_email = referral_email.lower().strip()
    logger.info(f"[REFERRAL] Processing referrals for {referral_email}")

    # Referrer MUST be subscribed
    subscription_service = SubscriptionService(referral_email)
    if not subscription_service.is_subscribed():
        logger.warning(f"[REFERRAL] Referrer not subscribed: {referral_email}")
        return {
            "success": False,
            "message": "Referrer is not subscribed",
            "created": 0,
            "updated": 0,
            "count": 0
        }

    # Validate referred emails
    clean_emails = []
    seen = set()

    for email in referred_emails:
        if len(clean_emails) >= settings.REFERRAL_MAX_EMAILS_PER_REQUEST:
            break

        email = email.lower().strip()
        if email in seen:
            continue

        try:
            validate_email(email)
            clean_emails.append(email)
            seen.add(email)
        except ValidationError:
            logger.warning(f"[REFERRAL] Invalid email skipped: {email}")

    logger.info(f"[REFERRAL] Valid emails after validation: {len(clean_emails)}")

    if not clean_emails:
        return {
            "success": False,
            "message": "No valid referral emails",
            "created": 0,
            "updated": 0,
            "count": 0
        }

    # Daily limit check
    today_count = DebUserRefferal.objects.filter(
        referral_email=referral_email,
        created_at__gte=today_start
    ).count()

    remaining_slots = max(
        0,
        settings.REFERRAL_DAILY_LIMIT - today_count
    )

    logger.info(
        f"[REFERRAL] Today count={today_count}, remaining slots={remaining_slots}"
    )

    if remaining_slots == 0:
        return {
            "success": False,
            "message": "Daily referral limit reached",
            "created": 0,
            "updated": 0,
            "count": 0
        }

    # Fetch existing referrals
    existing_refs = list(
        DebUserRefferal.objects.filter(
            referral_email=referral_email,
            referred_email__in=clean_emails
        ).values("id", "referred_email", "created_at")
    )

    recent_referrals = set()
    existing_map = {}

    for ref in existing_refs:
        email = ref["referred_email"]
        existing_map[email] = ref["id"]

        if ref["created_at"] >= recent_block_date:
            recent_referrals.add(email)

    logger.info(
        f"[REFERRAL] Existing={len(existing_map)}, "
        f"recently blocked={len(recent_referrals)}"
    )

    eligible_emails = [
        email for email in clean_emails
        if email not in recent_referrals
    ]

    if not eligible_emails:
        return {
            "success": False,
            "message": "All emails were recently referred",
            "created": 0,
            "updated": 0,
            "count": 0
        }

    # Filter already subscribed users
    subscribed_emails = set(
        DebSubscription.objects.filter(
            user_email__in=eligible_emails,
            subscription_status=1
        ).values_list("user_email", flat=True)
    )

    final_emails = [
        email for email in eligible_emails
        if email not in subscribed_emails
    ]

    logger.info(
        f"[REFERRAL] Subscribed filtered out={len(subscribed_emails)}, "
        f"final emails={len(final_emails)}"
    )

    if not final_emails:
        return {
            "success": False,
            "message": "All referred users are already subscribed",
            "created": 0,
            "updated": 0,
            "count": 0
        }

    # Split update vs create
    to_update_ids = [
        existing_map[email]
        for email in final_emails
        if email in existing_map
    ]

    to_create = [
        DebUserRefferal(
            referral_email=referral_email,
            referred_email=email,
            is_invitation_sent=False,
            created_by=1,
            updated_by=1,
            created_at=now,
            updated_at=now
        )
        for email in final_emails
        if email not in existing_map
    ]

    logger.info(
        f"[REFERRAL] To update={len(to_update_ids)}, "
        f"to create={len(to_create)}"
    )

    # Bulk update
    if to_update_ids:
        DebUserRefferal.objects.filter(
            id__in=to_update_ids
        ).update(
            refer_count=F("refer_count") + 1,
            updated_at=now,
            updated_by=1
        )

    # Bulk create
    if to_create:
        DebUserRefferal.objects.bulk_create(to_create)

    message_parts = []
    if to_create:
        message_parts.append(f"{len(to_create)} created")
    if to_update_ids:
        message_parts.append(f"{len(to_update_ids)} updated")

    return {
        "success": True,
        "message": "Referrals processed successfully: " + ", ".join(message_parts),
        "created": len(to_create),
        "updated": len(to_update_ids),
        "count": len(final_emails)
    }
