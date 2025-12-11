from django.apps import AppConfig


class PresignupConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'presignup'

    def ready(self):
        from . import signals
