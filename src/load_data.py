
import pandas as pd

from src.db.database import engine
from src.settings import settings


CSV_PATH = settings.RAW_DATA_DIR / "hour.csv"


def main() -> None:
    df = pd.read_csv(CSV_PATH)

    df["timestamp"] = (
        pd.to_datetime(df["dteday"])
        + pd.to_timedelta(df["hr"], unit="h")
    )

    columns = [
        "timestamp",
        "season",
        "yr",
        "mnth",
        "hr",
        "holiday",
        "weekday",
        "workingday",
        "weathersit",
        "temp",
        "atemp",
        "hum",
        "windspeed",
        "cnt",
    ]

    df = df[columns]
    records = list(df.itertuples(index=False, name=None))

    query = """
        INSERT INTO bike_demand (
            timestamp, season, yr, mnth, hr,
            holiday, weekday, workingday, weathersit,
            temp, atemp, hum, windspeed, cnt
        )
        VALUES (
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s,
            %s, %s, %s, %s, %s
        )
        ON CONFLICT (timestamp) DO NOTHING;
    """

    connection = engine.raw_connection()

    try:
        with connection.cursor() as cursor:
            cursor.executemany(query, records)

            cursor.execute("SELECT COUNT(*) FROM bike_demand")
            count = cursor.fetchone()[0]

        connection.commit()
    finally:
        connection.close()

    print(f"CSV rows: {len(df)}")
    print(f"Rows in PostgreSQL: {count}")


if __name__ == "__main__":
    main()
