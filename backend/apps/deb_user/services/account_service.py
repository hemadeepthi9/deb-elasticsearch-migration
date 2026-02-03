from backend.apps.deb_user.models.deb_user_model  import DebUser


class AccountService:

    def __init__(self, email: str):
        self.email = email

    def exists(self) -> bool:
        return DebUser.objects.filter(email=self.email).exists()

    def get(self):
        return DebUser.objects.filter(email=self.email).first()
    
    def get_email(self) -> str:
        user = DebUser.objects.filter(id=self.user_id).first()
        return user.email if user else ""