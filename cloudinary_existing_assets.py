import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

import cloudinary
import cloudinary.api
from django.conf import settings

c = settings.CLOUDINARY_STORAGE
cloudinary.config(
    cloud_name=c["CLOUD_NAME"],
    api_key=c["API_KEY"],
    api_secret=c["API_SECRET"],
    secure=True,
)

for resource_type in ["image", "video", "raw"]:
    print(f"\n--- {resource_type.upper()} ---")
    cursor = None
    count = 0

    while True:
        kwargs = {
            "resource_type": resource_type,
            "type": "upload",
            "max_results": 500,
            "prefix": "media/",
        }
        if cursor:
            kwargs["next_cursor"] = cursor

        result = cloudinary.api.resources(**kwargs)

        for item in result.get("resources", []):
            count += 1
            print(item.get("public_id"), item.get("format"))

        cursor = result.get("next_cursor")
        if not cursor:
            break

    print("TOTAL:", count)

