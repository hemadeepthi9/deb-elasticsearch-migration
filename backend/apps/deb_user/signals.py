from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from backend.apps.deb_user.models.deb_blocked_emails_model import DebBlockedEmail
from backend.apps.deb_user.services.redis_blocked_emails_service import (
    add_email_to_redis,
    remove_email_from_redis,
)

print("deb_user signals loaded")


@receiver(post_save, sender=DebBlockedEmail)
def add_blocked_email(sender, instance, created, **kwargs):
    print("POST SAVE SIGNAL TRIGGERED")
    if created:
        print("Email added:", instance.email)
        add_email_to_redis(instance.email)   


@receiver(post_delete, sender=DebBlockedEmail)
def delete_blocked_email(sender, instance, **kwargs):
    
    print(f"[Signal] Blocked email deleted: {instance.email}")
    
    
    remove_email_from_redis(instance.email)