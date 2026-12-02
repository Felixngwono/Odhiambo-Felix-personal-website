import os, csv, django, cloudinary, cloudinary.api
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

from django.conf import settings

c = settings.CLOUDINARY_STORAGE
cloudinary.config(
    cloud_name=c["CLOUD_NAME"],
    api_key=c["API_KEY"],
    api_secret=c["API_SECRET"],
    secure=True,
)

with open("cloudinary_upload_report.csv", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

pending = [r for r in rows if r["status"] == "UPLOADED_VERIFY_PENDING"]

found = 0
missing = 0

for row in pending:
    name = row["stored_name"]
    public_id = "media/" + str(Path(name).with_suffix("")).replace("\\", "/")

    try:
        asset = cloudinary.api.resource(public_id, resource_type="image")
        print("CONFIRMED:", name, "|", asset["public_id"])
        found += 1
    except cloudinary.exceptions.NotFound:
        print("NOT FOUND:", name)
        missing += 1

print("\nAPI VERIFICATION")
print("CONFIRMED:", found)
print("NOT FOUND:", missing)
