import os
import csv
import django
import requests

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

from django.core.files.storage import default_storage
from cloudinary_storage.storage import VideoMediaCloudinaryStorage, RawMediaCloudinaryStorage

video_storage = VideoMediaCloudinaryStorage()
raw_storage = RawMediaCloudinaryStorage()

passed = 0
failed = 0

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
            url = storage.url(name)
            response = requests.get(url, stream=True, timeout=30)
            status = response.status_code
            response.close()

            if status == 200:
                passed += 1
                print("HTTP 200:", name)
            else:
                failed += 1
                print("HTTP", status, ":", name)

        except Exception as e:
            failed += 1
            print("ERROR:", name, str(e))

print("\nDELIVERY URL SUMMARY")
print("TOTAL:", passed + failed)
print("HTTP 200:", passed)
print("FAILED:", failed)
