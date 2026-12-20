import pandas as pd
from sqlalchemy.dialects.postgresql.dml import insert
from sqlalchemy.orm.session import Session

from src.db.models import BikePrediction


def save_predictions(
    session: Session,
    predictions_df: pd.DataFrame
) -> None:

    if predictions_df.empty:
        raise ValueError("Predictions DataFrame is empty")

    records = predictions_df.to_dict(orient="records")

    stmt = insert(BikePrediction).values(records)
    stmt = stmt.on_conflict_do_update(
        index_elements=[
            BikePrediction.prediction_date,
            BikePrediction.prediction_hour,
        ],
        set_={
            "predicted_cnt": stmt.excluded.predicted_cnt,
            "model_name": stmt.excluded.model_name,
        },
    )
    session.execute(stmt)
