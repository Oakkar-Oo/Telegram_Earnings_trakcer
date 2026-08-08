from db import connect

with connect() as c:
    tables = [r[0] for r in c.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")]
    print("Tables:", tables)

    for t in tables:
        cols = [r[1] for r in c.execute(f"PRAGMA table_info({t})")]
        count = c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"{t}: {count} rows — {cols}")