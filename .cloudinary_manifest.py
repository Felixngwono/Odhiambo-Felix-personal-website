import os
import csv
import django
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

from django.apps import apps
from django.conf import settings
from django.db import models

root = Path(settings.MEDIA_ROOT)
output = Path("cloudinary_migration_manifest.csv")

rows = []
missing = set()
unique_files = set()

for model in apps.get_app_config("StoryTeller").get_models():
    for field in model._meta.concrete_fields:
        if not isinstance(field, models.FileField):
            continue

        for pk, value in model.objects.values_list(
            "pk", field.name
        ).iterator():
            if not value:
                continue

            name = str(value).replace("\\", "/")
            local = root / name

            if local.is_file():
                unique_files.add(name)
                rows.append({
                    "model": model.__name__,
                    "record_id": pk,
                    "field": field.name,
                    "stored_name": name,
                    "local_path": str(local.resolve()),
                    "size_bytes": local.stat().st_size,
                })
            else:
                missing.add(name)

with output.open("w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "model", "record_id", "field",
            "stored_name", "local_path", "size_bytes"
        ]
    )
    writer.writeheader()
    writer.writerows(rows)

print("MANIFEST:", output.resolve())
print("DATABASE REFERENCES WITH LOCAL FILES:", len(rows))
print("UNIQUE LOCAL FILES:", len(unique_files))
print("MISSING REFERENCES:", len(missing))
print("MANIFEST SIZE:", output.stat().st_size, "bytes")
