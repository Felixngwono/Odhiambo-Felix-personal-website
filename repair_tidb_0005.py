import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

from django.db import connection

table = "StoryTeller_imagegallery"
constraint = "StoryTeller_imagegal_uploaded_by_id_a38beab1_fk_StoryTell"

with connection.cursor() as cursor:
    cursor.execute(f"SHOW COLUMNS FROM `{table}`")
    columns = {row[0] for row in cursor.fetchall()}

    if "uploaded_by_id" not in columns:
        print("Adding uploaded_by_id...")
        cursor.execute(
            f"ALTER TABLE `{table}` ADD COLUMN `uploaded_by_id` bigint NULL"
        )

    cursor.execute(f"SHOW CREATE TABLE `{table}`")
    definition = cursor.fetchone()[1]

    if constraint not in definition:
        print("Adding uploaded_by foreign key...")
        cursor.execute(
            f"ALTER TABLE `{table}` ADD CONSTRAINT `{constraint}` "
            "FOREIGN KEY (`uploaded_by_id`) REFERENCES `StoryTeller_myuser` (`id`)"
        )

    cursor.execute(f"SHOW COLUMNS FROM `{table}`")
    columns = {row[0] for row in cursor.fetchall()}

    if "views" not in columns:
        print("Adding views...")
        cursor.execute(
            f"ALTER TABLE `{table}` ADD COLUMN `views` int unsigned NOT NULL DEFAULT 0"
        )
        cursor.execute(
            f"ALTER TABLE `{table}` ALTER COLUMN `views` DROP DEFAULT"
        )

    cursor.execute(f"SHOW CREATE TABLE `{table}`")
    print("\nUPDATED TABLE:")
    print(cursor.fetchone()[1])

print("\nREPAIR STEPS COMPLETED.")
