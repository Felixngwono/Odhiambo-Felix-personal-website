import os, csv, time, django, cloudinary, cloudinary.uploader, cloudinary.api, requests
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

from django.conf import settings
from django.core.files.storage import default_storage
from cloudinary_storage.storage import VideoMediaCloudinaryStorage, RawMediaCloudinaryStorage

c = settings.CLOUDINARY_STORAGE
cloudinary.config(cloud_name=c["CLOUD_NAME"], api_key=c["API_KEY"], api_secret=c["API_SECRET"], secure=True)

video_storage = VideoMediaCloudinaryStorage()
raw_storage = RawMediaCloudinaryStorage()
manifest = Path("cloudinary_migration_manifest.csv")
report = Path("cloudinary_upload_report.csv")
excluded = {"profiles/20230823_232505.jpg"}
video_ext = {".mp4", ".mov", ".avi", ".webm", ".mkv"}
raw_ext = {".pdf", ".doc", ".docx", ".xls", ".xlsx"}

with manifest.open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

results = []
uploaded = skipped = failed = 0

for row in rows:
    name = row["stored_name"].replace("\\", "/")
    path = Path(row["local_path"])
    ext = path.suffix.lower()

    if name in excluded:
        print("PRESERVED:", name)
        skipped += 1
        results.append([name, "PRESERVED_EXISTING"])
        continue

    if ext in video_ext:
        kind, storage = "video", video_storage
        public_id = "media/" + str(Path(name).with_suffix(""))
    elif ext in raw_ext:
        kind, storage = "raw", raw_storage
        public_id = "media/" + name
    else:
        kind, storage = "image", default_storage
        public_id = "media/" + str(Path(name).with_suffix(""))

    public_id = public_id.replace("\\", "/")

    try:
        if not path.is_file():
            raise FileNotFoundError(path)

        try:
            cloudinary.api.resource(public_id, resource_type=kind)
            print("ALREADY EXISTS - PRESERVED:", name)
            skipped += 1
            results.append([name, "EXISTING_PRESERVED"])
            continue
        except cloudinary.exceptions.NotFound:
            pass

        response = cloudinary.uploader.upload(
            str(path),
            public_id=public_id,
            resource_type=kind,
            overwrite=False,
            use_filename=False,
            unique_filename=False,
        )
        uploaded += 1

        url = storage.url(name)
        status = requests.head(url, timeout=30).status_code
        if status == 200:
            print("UPLOADED AND VERIFIED:", name)
            results.append([name, "UPLOADED_VERIFIED"])
        else:
            print("UPLOADED - VERIFICATION PENDING:", name, status)
            results.append([name, "UPLOADED_VERIFY_PENDING"])

    except Exception as e:
        failed += 1
        print("FAILED:", name, str(e))
        results.append([name, "FAILED: " + str(e)])

with report.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["stored_name", "status"])
    writer.writerows(results)

print("\nUPLOAD SUMMARY")
print("Uploaded:", uploaded)
print("Skipped/preserved:", skipped)
print("Failed:", failed)
print("Report:", report.resolve())
