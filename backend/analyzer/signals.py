import logging

from django.conf import settings
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import Resume, AnalysisResult

logger = logging.getLogger(__name__)


@receiver(post_delete, sender=Resume)
def delete_resume_file(sender, instance, **kwargs):
    if instance.file_path:
        try:
            import os
            from django.conf import settings

            file_path = os.path.join(settings.MEDIA_ROOT, instance.file_path.name)
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Deleted resume file: {file_path}")
        except Exception as e:
            logger.error(f"Error deleting resume file: {e}")


@receiver(post_delete, sender=AnalysisResult)
def delete_report_file(sender, instance, **kwargs):
    if instance.report_path:
        try:
            import os
            from django.conf import settings

            file_path = os.path.join(settings.MEDIA_ROOT, instance.report_path.name)
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Deleted report file: {file_path}")
        except Exception as e:
            logger.error(f"Error deleting report file: {e}")
