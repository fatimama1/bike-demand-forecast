
from datetime import date, datetime

from sqlalchemy import (
    REAL,
    CheckConstraint,
    Date,
    DateTime,
    Integer,
    SmallInteger,
    String,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass

class BikeDemand(Base):
    __tablename__ = "bike_demand"

    timestamp: Mapped[datetime] = mapped_column(DateTime, primary_key=True)

    season: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    yr: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    mnth: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    hr: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    holiday: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    weekday: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    workingday: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    weathersit: Mapped[int] = mapped_column(SmallInteger, nullable=False)

    temp: Mapped[float] = mapped_column(REAL, nullable=False)
    atemp: Mapped[float] = mapped_column(REAL, nullable=False)
    hum: Mapped[float] = mapped_column(REAL, nullable=False)
    windspeed: Mapped[float] = mapped_column(REAL, nullable=False)

    cnt: Mapped[int] = mapped_column(Integer, nullable=False)

class BikePrediction(Base):
    __tablename__ = "bike_predictions"

    __table_args__ = (
        CheckConstraint(
            "prediction_hour BETWEEN 0 AND 23",
            name="check_prediction_hour",
        ),
        CheckConstraint(
            "predicted_cnt >= 0",
            name="check_predicted_cnt",
        ),
    )

    prediction_date: Mapped[date] = mapped_column(Date, primary_key=True)
    prediction_hour: Mapped[int] = mapped_column(SmallInteger, primary_key=True)

    predicted_cnt: Mapped[int] = mapped_column(Integer, nullable=False)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
