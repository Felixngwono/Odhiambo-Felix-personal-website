import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

import cloudinary.api

files = [
    "StoryTeller.png",
    "IMG_20260708_074227.jpg",
    "IMG-20250330-WA0007.jpg",
    "WIN_20260223_20_14_36_Pro.jpg",
    "Fel14.jpg",
    "IMG_20250330_142610_1.jpg",
    "IMG_20240404_181640_1_dUiNaD7.jpg",
    "IMG_20250704_094113_HDR.jpg",
    "IMG-20231206-WA0003_vNaOA0k.jpg",
    "WIN_20260223_20_14_40_Pro.jpg",
    "WIN_20260223_20_15_12_Pro.jpg",
    "IMG_20260708_1045382.jpg",
]

for name in files:
    public_id = "media/gallery_images/" + os.path.splitext(name)[0]
    try:
        cloudinary.api.resource(public_id, resource_type="image")
        print("FOUND  :", name)
    except Exception as e:
        if getattr(e, "http_code", None) == 404:
            print("ABSENT :", name)
        else:
            print("ERROR  :", name, str(e))
