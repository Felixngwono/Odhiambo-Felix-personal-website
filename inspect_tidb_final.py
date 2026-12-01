import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SHOW CREATE TABLE StoryTeller_myuser")
    print("USER TABLE:")
    print(cursor.fetchone()[1])

    cursor.execute("SELECT COUNT(*) FROM StoryTeller_imagegallery")
    print("\nGALLERY ROWS:", cursor.fetchone()[0])

    cursor.execute("SHOW INDEX FROM StoryTeller_imagegallery")
    print("\nGALLERY INDEXES:")
    for row in cursor.fetchall():
        print(row[2], row[4])
