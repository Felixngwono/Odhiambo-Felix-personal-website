import os
import csv
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

from django.core.files.storage import default_storage
from cloudinary_storage.storage import VideoMediaCloudinaryStorage, RawMediaCloudinaryStorage

video_storage = VideoMediaCloudinaryStorage()
raw_storage = RawMediaCloudinaryStorage()

results = []

with open("cloudinary_upload_report.csv", newline="", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        name = row["stored_name"]
        ext = os.path.splitext(name)[1].lower()

        if ext in {".mp4", ".mov", ".avi", ".webm"}:
            storage = video_storage
        elif ext in {".pdf", ".doc", ".docx", ".txt"}:
            storage = raw_storage
        else:
            storage = default_storage

        try:
            exists = storage.exists(name)
            results.append((name, exists))
            print(("OK      " if exists else "MISSING "), name)
        except Exception as e:
            results.append((name, False))
            print("ERROR   ", name, str(e))

print("\nVERIFICATION SUMMARY")
print("TOTAL:", len(results))
print("CONFIRMED:", sum(ok for _, ok in results))
print("FAILED:", sum(not ok for _, ok in results))
