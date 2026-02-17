from django.apps import AppConfig


class NewsConfig(AppConfig):
    default_auto_field = "django.db.models.AutoField"
    name = "backend.apps.deb_user"

    def ready(self):
        import backend.apps.deb_user.signals
