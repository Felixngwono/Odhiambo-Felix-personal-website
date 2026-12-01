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

with source.cursor() as src, tidb.cursor() as dst:
    src.execute("SHOW TABLES")
    tables = [row[0] for row in src.fetchall()]

    print(f"{'TABLE':45} {'SOURCE':>10} {'TIDB':>10}")

    for table in tables:
        src.execute(f"SELECT COUNT(*) FROM `{table}`")
        source_count = src.fetchone()[0]

        dst.execute(f"SELECT COUNT(*) FROM `{table}`")
        tidb_count = dst.fetchone()[0]

        print(f"{table:45} {source_count:10} {tidb_count:10}")

source.close()
