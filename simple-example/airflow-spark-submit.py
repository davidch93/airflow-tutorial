from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 0,
}

APPLICATION_FILE_PATH = "~/spark/spark-create-orc-from-hbase-1.0.0-jar-with-dependencies.jar"

with DAG(
    dag_id="airflow-spark-submit",
    default_args=default_args,
    start_date=datetime(2017, 12, 12),
    schedule=timedelta(days=1),
) as dag:
    BashOperator(
        task_id="spark-submit-java",
        bash_command="spark-submit " + APPLICATION_FILE_PATH,
    )
