from datetime import date, datetime, time, timedelta

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.db import BikeDemand


def prepare_features(
    session: Session,
    target_date: date
) -> pd.DataFrame:
    start_datetime = datetime.combine(target_date, time.min)
    end_datetime = start_datetime +timedelta(days=1)

    lag_start = start_datetime - timedelta(days=7)
    lag_end = end_datetime - timedelta(days=7)

    query = (
            select(
                BikeDemand.timestamp,
                BikeDemand.season,
                BikeDemand.yr,
                BikeDemand.mnth,
                BikeDemand.hr,
                BikeDemand.holiday,
                BikeDemand.weekday,
                BikeDemand.workingday,
                BikeDemand.weathersit,
                BikeDemand.temp,
                BikeDemand.atemp,
                BikeDemand.hum,
                BikeDemand.windspeed,
                BikeDemand.cnt,
            )
            .where(
                (
                    (BikeDemand.timestamp >= start_datetime)
                    & (BikeDemand.timestamp < end_datetime)
                )
                |
                (
                    (BikeDemand.timestamp >= lag_start)
                    & (BikeDemand.timestamp < lag_end)
                )
            )
            .order_by(BikeDemand.timestamp)
        )

    rows = session.execute(query).mappings().all()
    df = pd.DataFrame([dict(row) for row in rows])

    target_df = df[
        (df["timestamp"] >= start_datetime)
        & (df["timestamp"] < end_datetime)
    ].copy()

    lag_df = df[
        (df["timestamp"] >= lag_start)
        & (df["timestamp"] < lag_end)
    ].copy()

    if len(target_df) != 24:
        raise ValueError(
            f"Expected 24 target rows, got {len(target_df)} "
            f"for {target_date}"
        )

    if len(lag_df) != 24:
        raise ValueError(
            f"Expected 24 lag rows, got {len(lag_df)} "
            f"for {target_date - timedelta(days=7)}"
        )

    target_df["lag_168"] = lag_df["cnt"].to_numpy()

    target_df = target_df.sort_values("timestamp").reset_index(drop=True)  # pyright: ignore[reportCallIssue]

    features = [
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
        "lag_168",
    ]

    return target_df.loc[:, features].copy()
