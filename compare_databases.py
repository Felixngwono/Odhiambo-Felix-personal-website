import os
import django
import pymysql

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FelloMarley.settings")
django.setup()

from django.db import connection as tidb

source = pymysql.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password="",
    database="jakamolo",
    charset="utf8mb4"
)

def inspect(conn):
    result = {}
    with conn.cursor() as cursor:
        cursor.execute("SHOW TABLES")
        tables = [row[0] for row in cursor.fetchall()]

        for table in tables:
            cursor.execute(f"SHOW COLUMNS FROM `{table}`")
            result[table.lower()] = {
                row[0].lower() for row in cursor.fetchall()
            }
    return result

try:
    old = inspect(source)
    new = inspect(tidb)

    print("SOURCE TABLES:", len(old))
    print("TIDB TABLES:", len(new))

    print("\nTABLES ONLY IN SOURCE:")
    for table in sorted(old.keys() - new.keys()):
        print(" ", table)

    print("\nTABLES ONLY IN TIDB:")
    for table in sorted(new.keys() - old.keys()):
        print(" ", table)

    print("\nCOLUMN DIFFERENCES:")
    differences = 0

    for table in sorted(old.keys() & new.keys()):
        missing = old[table] - new[table]
        extra = new[table] - old[table]

        if missing or extra:
            differences += 1
            print("\n", table)
            if missing:
                print("  Missing in TiDB:", sorted(missing))
            if extra:
                print("  Extra in TiDB:", sorted(extra))

    if differences == 0:
        print("No column-name differences in shared tables.")

finally:
    source.close()

print("\nSCHEMA COMPARISON COMPLETE.")
