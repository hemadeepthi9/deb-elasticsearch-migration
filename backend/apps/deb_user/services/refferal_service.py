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
from backend.apps.deb_user.utils.email_referral_email import prepare_deb_referral_email_base
from backend.apps.deb_user.tasks.email_thread_tasks import send_email_task
from backend.apps.deb_user.services.email_validate_service import EmailValidationService

logger = logging.getLogger(__name__)


@transaction.atomic
def process_referrals(referral_email, referred_emails):
    """
    This service processes a list of referral emails such that a user can refer a maximum of 54 emails per day, and each referrer–referred email pair can be 
    processed only once within a 7-day window; any email that does not meet these conditions is silently skipped, and referral emails are sent only to the 
    qualified email addresses.
    """
    
    now = timezone.now()
 
    MAX_PER_REQUEST = settings.REFERRAL_MAX_EMAILS_PER_REQUEST
    DAILY_LIMIT = settings.REFERRAL_DAILY_LIMIT
    RECENT_BLOCK_DAYS = settings.REFERRAL_RECENT_DAYS_BLOCK

    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    recent_block_date = now - timedelta(days=RECENT_BLOCK_DAYS)

    referral_email = referral_email.lower().strip()
    logger.info(f"[REFERRAL] Processing referrals for {referral_email}")

    if EmailValidationService.is_blocked_email(referral_email):
        logger.warning(f"[REFERRAL] Referrer email is blocked: {referral_email}")
        return {
            "success": False,
            "message": "Your email is deactivated. Referral is not allowed.",
            "created": 0,
            "updated": 0,
            "count": 0,
        }

   
    subscription = (
        DebSubscription.objects
        .filter(user_email=referral_email, subscription_status=1)
        .only("subscriber_name")
        .first()
    )

    if not subscription:
        return {
            "success": False,
            "message": "Referrer is not subscribed",
            "created": 0,
            "updated": 0,
            "count": 0,
        }

    referrer_name = (subscription.subscriber_name or "").strip()

    
    clean_emails = []
    seen = set()

    for raw_email in referred_emails:
        if len(clean_emails) >= MAX_PER_REQUEST:
            break

        email = raw_email.lower().strip()
        if email in seen:
            continue

        try:
            validate_email(email)
        except ValidationError:
            logger.warning(f"[REFERRAL] Invalid email skipped: {email}")
            continue

        seen.add(email)
        clean_emails.append(email)

    if not clean_emails:
        return {
            "success": False,
            "message": "No valid referral emails",
            "created": 0,
            "updated": 0,
            "count": 0,
        }

   
    all_refs = (
        DebUserRefferal.objects
        .filter(referral_email=referral_email)
        .values_list("id", "referred_email", "updated_at")
    )

    existing_map = {}
    recent_referrals = set()
    today_count = 0

    clean_email_set = set(clean_emails)

    for ref_id, email, updated_at in all_refs:
        
        if updated_at and updated_at >= today_start:
            today_count += 1

        
        if email in clean_email_set:
            existing_map[email] = ref_id

            
            if updated_at and updated_at >= recent_block_date:
                recent_referrals.add(email)

    remaining_slots = max(0, DAILY_LIMIT - today_count)

    if remaining_slots == 0:
        return {
            "success": False,
            "message": "Daily referral limit reached",
            "created": 0,
            "updated": 0,
            "count": 0,
        }

   
    

    eligible_emails = list(set(clean_emails) - recent_referrals)

    if not eligible_emails:
        return {
            "success": False,
            "message": "All emails were recently referred",
            "created": 0,
            "updated": 0,
            "count": 0,
        }

    
    subscribed_emails = set(
        DebSubscription.objects
        .filter(user_email__in=eligible_emails, subscription_status=1)
        .values_list("user_email", flat=True)
    )

    final_emails = list(set(eligible_emails) - subscribed_emails)

    if not final_emails:
        return {
            "success": False,
            "message": "All referred users are already subscribed",
            "created": 0,
            "updated": 0,
            "count": 0,
        }

    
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

    
    if to_update_ids:
        (
            DebUserRefferal.objects
            .filter(id__in=to_update_ids)
            .update(
                refer_count=F("refer_count") + 1,
                is_invitation_sent=True,
                updated_at=now,
                updated_by=1,
            )
        )

    if to_create:
        DebUserRefferal.objects.bulk_create(
            to_create,
            ignore_conflicts=True,
        )

    
    base_email_data = prepare_deb_referral_email_base(
        template_context={"referrer_name": referrer_name}
    )

    def send_referral_emails():
        for email in final_emails:
            email_data = {
                **base_email_data,
                "to": [email],
            }
            send_email_task(email_data)

    transaction.on_commit(send_referral_emails)

    return {
        "success": True,
        "message": "Referrals processed and emails queued successfully",
        "created": len(to_create),
        "updated": len(to_update_ids),
        "count": len(final_emails),
    }
