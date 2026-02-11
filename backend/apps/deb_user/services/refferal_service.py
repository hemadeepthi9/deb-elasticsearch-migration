import logging
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from django.core.exceptions import ValidationError

from backend.apps.deb_user.validators.email_validator import validate_email
from backend.apps.deb_user.models.deb_suscription_model import DebSubscription
from backend.apps.deb_user.models.deb_user_refferal_model import DebUserRefferal
from backend.apps.deb_user.utils.email_referral_email import prepare_deb_referral_email
from backend.apps.deb_user.tasks.email_thread_tasks import send_email_task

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

   
    # Validate referrer subscription & fetch referrer name
   
    subscription = DebSubscription.objects.filter(
        user_email=referral_email,
        subscription_status=1,
    ).only("subscriber_name").first()

    if not subscription:
        logger.warning(f"[REFERRAL] Referrer not subscribed: {referral_email}")
        return {
            "success": False,
            "message": "Referrer is not subscribed",
            "created": 0,
            "updated": 0,
            "count": 0,
        }

    referrer_name = subscription.subscriber_name.strip() 

    
    #  Validate referred emails
    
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

    if not clean_emails:
        return {
            "success": False,
            "message": "No valid referral emails",
            "created": 0,
            "updated": 0,
            "count": 0,
        }

   
    # Daily referral limit check
    
    today_count = DebUserRefferal.objects.filter(
        referral_email=referral_email,
        created_at__gte=today_start,
    ).count()

    remaining_slots = max(
        0,
        settings.REFERRAL_DAILY_LIMIT - today_count
    )

    if remaining_slots == 0:
        return {
            "success": False,
            "message": "Daily referral limit reached",
            "created": 0,
            "updated": 0,
            "count": 0,
        }

   
    # Fetch existing referrals
    
    existing_refs = list(
        DebUserRefferal.objects.filter(
            referral_email=referral_email,
            referred_email__in=clean_emails,
        ).values("id", "referred_email", "created_at")
    )

    existing_map = {}
    recent_referrals = set()

    for ref in existing_refs:
        email = ref["referred_email"]
        existing_map[email] = ref["id"]

        if ref["created_at"] >= recent_block_date:
            recent_referrals.add(email)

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
            "count": 0,
        }

   
    # Filter already subscribed users
    
    subscribed_emails = set(
        DebSubscription.objects.filter(
            user_email__in=eligible_emails,
            subscription_status=1,
        ).values_list("user_email", flat=True)
    )

    final_emails = [
        email for email in eligible_emails
        if email not in subscribed_emails
    ]

    if not final_emails:
        return {
            "success": False,
            "message": "All referred users are already subscribed",
            "created": 0,
            "updated": 0,
            "count": 0,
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
            is_invitation_sent=True,
            created_by=1,
            updated_by=1,
            created_at=now,
            updated_at=now,
        )
        for email in final_emails
        if email not in existing_map
    ]

  
    #  Bulk DB operations
    
    if to_update_ids:
        DebUserRefferal.objects.filter(
            id__in=to_update_ids
        ).update(
            refer_count=F("refer_count") + 1,
            is_invitation_sent=True,
            updated_at=now,
            updated_by=1,
        )

    if to_create:
        DebUserRefferal.objects.bulk_create(to_create)

   
    #  Send emails 
   
    for email in final_emails:
        email_data = prepare_deb_referral_email(
            email=email,
            template_context={
                "referrer_name": referrer_name,
            },
        )
        send_email_task(email_data)

    
    #  Final response
   
    return {
        "success": True,
        "message": "Referrals processed and emails sent successfully",
        "created": len(to_create),
        "updated": len(to_update_ids),
        "count": len(final_emails),
    }
