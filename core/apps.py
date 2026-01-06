from django.apps import AppConfig

class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        # Gelecekte sinyal veya başlangıç işlemleri için yer ayrıldı
        return super().ready()
