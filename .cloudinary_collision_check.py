import csv
from pathlib import Path

manifest = Path("cloudinary_migration_manifest.csv")
inventory = Path("cloudinary_existing_assets.txt")

raw = inventory.read_bytes()
if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
    content = raw.decode("utf-16")
else:
    content = raw.decode("utf-8-sig")

existing = set()
section = None

for line in content.splitlines():
    line = line.strip()

    if line == "--- IMAGE ---":
        section = "image"
        continue
    if line == "--- VIDEO ---":
        section = "video"
        continue
    if line == "--- RAW ---":
        section = "raw"
        continue
    if not line or section is None:
        continue

    parts = line.rsplit(" ", 1)
    if len(parts) == 2:
        public_id, fmt = parts
        existing.add((section, public_id.strip()))

collisions = []
safe = []

with manifest.open(encoding="utf-8-sig", newline="") as file:
    for row in csv.DictReader(file):
        name = row["stored_name"]
        suffix = Path(name).suffix.lower()

        if suffix in {".mp4", ".mov", ".avi", ".webm", ".mkv"}:
            resource_type = "video"
        elif suffix in {".pdf", ".doc", ".docx", ".xls", ".xlsx"}:
            resource_type = "raw"
        else:
            resource_type = "image"

        public_id = "media/" + str(Path(name).with_suffix("")).replace("\\", "/")

        if (resource_type, public_id) in existing:
            collisions.append((resource_type, public_id))
        else:
            safe.append((resource_type, public_id))

print("FILES WITHOUT MATCHING CLOUDINARY ASSETS:", len(safe))
print("POSSIBLE EXISTING-ASSET COLLISIONS:", len(collisions))

for resource_type, public_id in collisions:
    print("COLLISION:", resource_type, public_id)
