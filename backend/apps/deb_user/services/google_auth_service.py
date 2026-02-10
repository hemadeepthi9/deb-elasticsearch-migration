from django.utils import timezone
from backend.apps.deb_user.models.deb_user_model import DebUser
from backend.apps.deb_user.utils.jwt_utils import generate_tokens


class GoogleAuthService:
    
    def __init__(self, email: str, organization: str = None):
        self.email = email.lower().strip()
        self.organization = organization
        
    def signup(self, full_name: str, device_type=None, source_url=None):
     user = DebUser.objects.create(
        email=self.email,
        full_name=full_name,
        organization=self.organization,
        signup_mode=1,
        auth_verification_status=2,
        device_type=device_type,
        source_url=source_url,
        created_by=1,
        updated_by=1,
        created_at=timezone.now(),
        updated_at=timezone.now(),
    )

     access_token ,access_expiry = generate_tokens(user, months=6)
     return  access_token ,access_expiry

    
    def login(self):
        user = DebUser.objects.get(email=self.email)

        user.last_login = timezone.now()
        user.login_mode = 1
        user.save(update_fields=["last_login","login_mode"])

        access_token ,access_expiry = generate_tokens(user, months=6)
        return access_token,access_expiry,user.organization, user.full_name
