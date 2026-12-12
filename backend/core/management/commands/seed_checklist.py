from django.core.management.base import BaseCommand

from core.constants import ACADEMIC_FILE_ITEMS, PERSONAL_FILE_ITEMS
from core.models import ChecklistItem, FileType


class Command(BaseCommand):
    help = "Load the AQM Academic File (21) and Personal File (10) checklist items."

    def handle(self, *args, **opts):
        for file_type, items in (
            (FileType.ACADEMIC, ACADEMIC_FILE_ITEMS),
            (FileType.PERSONAL, PERSONAL_FILE_ITEMS),
        ):
            for i, title in enumerate(items, start=1):
                ChecklistItem.objects.update_or_create(
                    file_type=file_type, sr_no=i, defaults={"title": title}
                )
        self.stdout.write(self.style.SUCCESS("Checklist items loaded."))
