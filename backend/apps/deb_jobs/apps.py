from django.apps import AppConfig


class DebJobsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "backend.apps.deb_jobs"

    def ready(self):
        """Import signals when the app is ready."""
        import backend.apps.deb_jobs.signals  
