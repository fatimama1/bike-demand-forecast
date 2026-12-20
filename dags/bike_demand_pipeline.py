
from datetime import date, timedelta

import pendulum

from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator

from src.main import run_pipeline


def execute_pipeline(**context) -> None:
    dag_run = context.get("dag_run")
    conf = dag_run.conf if dag_run and dag_run.conf else {}

    target_date_str = conf.get("target_date", "2012-12-01")
    target_date = date.fromisoformat(target_date_str)

    run_pipeline(target_date=target_date)


with DAG(
    dag_id="bike_demand_pipeline",
    description="Bike demand forecasting pipeline",
    start_date=pendulum.datetime(2012, 12, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    default_args={
        "owner": "bike-demand",
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
    tags=["bike-demand", "forecasting"],
) as dag:

    run_forecast = PythonOperator(
        task_id="run_forecast",
        python_callable=execute_pipeline,
    )
