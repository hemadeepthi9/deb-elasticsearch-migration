from django.utils import timezone

from backend.apps.deb_user.models.deb_user_model import DebUser
from backend.apps.deb_user.services.account_service import AccountService
from backend.apps.deb_user.utils.jwt_utils import generate_tokens


class EmailAuthService:

    def __init__(self, email: str):
        self.email = email
        self.account_service = AccountService(email)

    def signup(self, full_name, organization, verification_status, device_type=None, source_url=None):
        user = DebUser.objects.create(
        email=self.email,
        full_name=full_name,
        organization=organization,
        signup_mode=0,
        auth_verification_status=verification_status,
        device_type=device_type,
        source_url=source_url,
        created_by=1,
        updated_by=1,
        created_at=timezone.now(),
        updated_at=timezone.now(),
    )
        
        return user

    def login(self):
        user = self.account_service.get()  

        user.last_login = timezone.now()
        user.login_mode = 0  
        user.save(update_fields=["last_login", "login_mode"])


        access_token,access_expiry  = generate_tokens(user, months=6)
        return access_token,access_expiry, user.organization,user.full_name
    
    
    def update_verification_status(self, verification_status):
     user = self.account_service.get()

     user.auth_verification_status = verification_status
     user.updated_at = timezone.now()
     user.save(update_fields=["auth_verification_status", "updated_at"])
     access_token ,access_expiry  = generate_tokens(user, months=6)
     return (user.email, user.full_name,user.organization,access_token,access_expiry)
