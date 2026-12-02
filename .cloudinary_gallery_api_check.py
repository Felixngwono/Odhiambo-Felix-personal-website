import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

import cloudinary.api

files = [
    "wst.jpg",
    "74c1e581e08c4cb6849db13eb598fbc9.jpg",
    "IMG_20250704_094113_HDR.jpg",
    "IMG-20231206-WA0003_vNaOA0k.jpg",
    "3E0D6A3A6E21709C14D076FCD8665602C654C9A8.jpg",
    "IMG-20250724-WA0011.jpg",
    "IMG_202308225_223618276_UXMIaNB.jpg",
    "IMG_20240203_190720_2_3TEzvuH.jpg",
]

print("DIRECT CLOUDINARY API CHECK")
for name in files:
    public_id = "media/gallery_images/" + os.path.splitext(name)[0]
    try:
        result = cloudinary.api.resource(public_id, resource_type="image")
        print("FOUND:", name, "|", result.get("secure_url"))
    except Exception as e:
        print("NOT FOUND:", name, "|", str(e))
