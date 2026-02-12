from backend.apps.deb_user.models.deb_user_model  import DebUser


class AccountService:

    def __init__(self, email: str):
        self.email = email

    def exists(self):
     user = DebUser.objects.filter(email=self.email).first()
     return user is not None, user.full_name if user else None

    
    def signupexists(self):
     user = DebUser.objects.filter(email=self.email).values(
        "auth_verification_status"
    ).first()

     if not user:
        return False

     status = user["auth_verification_status"]

     if status is None:
        return False, status

     return True, status , 


    def get(self):
        return DebUser.objects.filter(email=self.email).first()
    
    def get_email(self) -> str:
        user = DebUser.objects.filter(id=self.user_id).first()
        return user.email if user else ""