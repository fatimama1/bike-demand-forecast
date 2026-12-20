import logging
from datetime import date

from src.db import SessionLocal
from src.predict import predict_demand
from src.prepare_data import prepare_features
from src.save_predictions import save_predictions
from src.settings import setup_logging

logger = logging.getLogger(__name__)

def run_pipeline(target_date: date) -> None:
    logger.info("Start pipeline")

    with SessionLocal() as session:
        features_df = prepare_features(session=session, target_date=target_date,)

        predict_df = predict_demand(features_df=features_df, target_date=target_date,)

        save_predictions(session=session, predictions_df=predict_df,)

        session.commit()

        logger.info(
            "Successfully saved predictions for %s",
            target_date,
        )

if __name__ == "__main__":
    setup_logging()

    tomorrow = date(2012, 12, 1)

    run_pipeline(target_date=tomorrow)
