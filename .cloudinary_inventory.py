import os
import django
from pathlib import Path
from collections import defaultdict

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

from django.apps import apps
from django.conf import settings
from django.db import models

root = Path(settings.MEDIA_ROOT)
field_report = []
referenced = set()
missing = set()
sizes = {}

for model in apps.get_app_config("StoryTeller").get_models():
    for field in model._meta.concrete_fields:
        if isinstance(field, models.FileField):
            total = 0

            for pk, name in model.objects.values_list(
                "pk", field.name
            ).iterator():
                if not name:
                    continue

                total += 1
                name = str(name).replace("\\", "/")
                referenced.add(name)

                local = root / name

                if local.is_file():
                    sizes[name] = local.stat().st_size
                else:
                    missing.add(name)

            if total:
                field_report.append(
                    (model.__name__, field.name, total)
                )

print("\nDATABASE FILE REFERENCES")
for model, field, count in field_report:
    print(f"{model}.{field}: {count}")

print("\nUNIQUE REFERENCED FILES:", len(referenced))
print("FOUND LOCALLY:", len(sizes))
print("MISSING LOCALLY:", len(missing))
print(
    "REFERENCED SIZE (MB):",
    round(sum(sizes.values()) / (1024 * 1024), 2)
)

print("\nMISSING FILE REFERENCES:")
for name in sorted(missing):
    print(name)

