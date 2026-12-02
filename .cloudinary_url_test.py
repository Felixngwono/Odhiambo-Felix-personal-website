import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

import cloudinary
import cloudinary.uploader
import requests
from pathlib import Path
from django.core.files.storage import default_storage
from cloudinary_storage.storage import VideoMediaCloudinaryStorage

tests = [
    (Path("media/blog_images/carrots.jpg"),
     "media/cloudinary_migration_test/check/carrots",
     "cloudinary_migration_test/check/carrots.jpg",
     "image", default_storage),

    (Path("media/gallery_videos/My_team_.mp4"),
     "media/cloudinary_migration_test/check/My_team_",
     "cloudinary_migration_test/check/My_team_.mp4",
     "video", VideoMediaCloudinaryStorage()),
]

uploaded = []

try:
    for path, public_id, name, resource_type, storage in tests:
        print("\n---", resource_type.upper(), "---")

        result = cloudinary.uploader.upload(
            str(path),
            public_id=public_id,
            resource_type=resource_type,
            overwrite=True,
        )
        uploaded.append((public_id, resource_type))

        django_url = storage.url(name)
        actual_url = result["secure_url"]

        print("PUBLIC ID:", result["public_id"])
        print("VERSION:", result["version"])
        print("CLOUDINARY URL:", actual_url)
        print("DJANGO URL:", django_url)
        print("CLOUDINARY URL STATUS:", requests.head(actual_url).status_code)
        print("DJANGO URL STATUS:", requests.head(django_url).status_code)

finally:
    for public_id, resource_type in uploaded:
        print("CLEANUP:", cloudinary.uploader.destroy(
            public_id, resource_type=resource_type
        ))
