import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SHOW CREATE TABLE StoryTeller_imagegallery")
    print("\nTABLE DEFINITION:")
    print(cursor.fetchone()[1])

    cursor.execute("""
        SELECT app, name
        FROM django_migrations
        WHERE app = 'StoryTeller'
        ORDER BY name
    """)
    print("\nAPPLIED STORYTELLER MIGRATIONS:")
    for row in cursor.fetchall():
        print(row[1])
