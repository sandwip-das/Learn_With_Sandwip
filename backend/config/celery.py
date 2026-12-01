import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("learn_with_sandwip", include=["config.tasks"])
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
app.conf.beat_schedule = {
    "send-pending-email-notifications": {
        "task": "config.tasks.send_pending_email_notifications",
        "schedule": 60.0,
    },
    "purge-expired-identity-records": {
        "task": "config.tasks.purge_expired_identity_records",
        "schedule": 3600.0,
    },
    "purge-expired-export-jobs": {
        "task": "config.tasks.purge_expired_export_jobs",
        "schedule": 86400.0,
    },
}
