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

try:
    # Read all original portfolio records first.
    source_data = {}

    with source.cursor() as src:
        src.execute("SHOW TABLES")
        source_tables = [
            row[0] for row in src.fetchall()
            if row[0].lower().startswith("storyteller_")
        ]

        for table in source_tables:
            src.execute(f"SELECT * FROM `{table}`")
            columns = [item[0] for item in src.description]
            source_data[table.lower()] = (columns, src.fetchall())

    with tidb.cursor() as dst:
        dst.execute("SHOW TABLES")
        target_tables = {
            row[0].lower(): row[0] for row in dst.fetchall()
        }

        missing = set(source_data) - set(target_tables)
        if missing:
            raise RuntimeError(f"Missing TiDB tables: {sorted(missing)}")

        # Disable FK checks for this connection during the ordered replacement.
        dst.execute("SET FOREIGN_KEY_CHECKS=0")

        try:
            tidb.set_autocommit(False)

            # Clear only StoryTeller application tables.
            for table in source_data:
                actual = target_tables[table]
                dst.execute(f"DELETE FROM `{actual}`")

            # Restore original rows and IDs.
            for table, (columns, rows) in source_data.items():
                if not rows:
                    continue

                actual = target_tables[table]
                names = ", ".join(f"`{c}`" for c in columns)
                placeholders = ", ".join(["%s"] * len(columns))

                sql = (
                    f"INSERT INTO `{actual}` ({names}) "
                    f"VALUES ({placeholders})"
                )

                dst.executemany(sql, rows)
                print(f"{actual}: copied {len(rows)} records")

            tidb.commit()
            print("\nDATA TRANSFER COMMITTED.")

        except Exception:
            tidb.rollback()
            raise

        finally:
            tidb.set_autocommit(True)
            dst.execute("SET FOREIGN_KEY_CHECKS=1")

finally:
    source.close()

print("PORTFOLIO DATA TRANSFER COMPLETE.")
