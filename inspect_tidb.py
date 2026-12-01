import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

from django.db import connection

print("DATABASE:", connection.settings_dict["NAME"])

with connection.cursor() as cursor:
    cursor.execute("SHOW TABLES")
    tables = [row[0] for row in cursor.fetchall()]
    print("\nIMAGE GALLERY TABLES:")
    for table in tables:
        if "imagegallery" in table.lower():
            print("TABLE:", table)
            cursor.execute(f"SHOW COLUMNS FROM `{table}`")
            for column in cursor.fetchall():
                print(" ", column[0], column[1])
