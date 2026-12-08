from datetime import timedelta

import pendulum

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


PROJECT_ROOT = "/opt/rental_project"

TASK_RUNNER = (
    f"{PROJECT_ROOT}/airflow/include/run_pipeline_task.py"
)

default_args = {
    "owner": "iris",
    "retries": 0,
    "execution_timeout": timedelta(minutes=30),
}

with DAG(
    dag_id="chicago_rental_pipeline",
    description="Monthly Chicago rental data pipeline",
    default_args=default_args,
    #start_date=pendulum.datetime(
    #    2026, 12, 8, 9, 0,
    #    tz="America/Chicago"
    #).subtract(days=30),
    # schedule="0 9 8 * *",
    # schedule=None, 
    # catchup=False,"""
    start_date=pendulum.datetime(
        2027, 1, 8, 9, 0,
        tz="America/Chicago"
    ),
    schedule="0 9 8 * *",
    catchup=False,
    max_active_runs=1,
    is_paused_upon_creation=True,
    tags=["rentcast", "snowflake", "dbt", "chicago"],
) as dag:

    extract_rentcast = BashOperator(
        task_id="extract_rentcast",
        bash_command=f"python {TASK_RUNNER} extract",
    )

    load_snowflake = BashOperator(
        task_id="load_snowflake",
        bash_command=f"python {TASK_RUNNER} load",
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"python {TASK_RUNNER} dbt",
    )

    extract_rentcast >> load_snowflake >> dbt_build