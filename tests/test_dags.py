from datetime import timedelta
from pathlib import Path

import pytest
from airflow.models import DagBag
from airflow.sdk.execution_time import macros

DAG_FOLDER = Path(__file__).resolve().parent.parent / "simple-example"


@pytest.fixture(scope="module")
def dagbag():
    return DagBag(dag_folder=str(DAG_FOLDER))


def test_dags_load(dagbag):
    assert dagbag.import_errors == {}
    assert sorted(dagbag.dags) == ["airflow-spark-submit", "airflow-test"]


@pytest.mark.parametrize("dag_id", ["airflow-spark-submit", "airflow-test"])
def test_dag_settings(dagbag, dag_id):
    dag = dagbag.dags[dag_id]
    assert dag.schedule == timedelta(days=1)
    for task in dag.tasks:
        assert task.owner == "airflow"


def test_spark_submit(dagbag):
    dag = dagbag.dags["airflow-spark-submit"]
    assert [t.task_id for t in dag.tasks] == ["spark-submit-java"]
    task = dag.get_task("spark-submit-java")
    assert task.retries == 0
    assert task.bash_command == (
        "spark-submit ~/spark/spark-create-orc-from-hbase-1.0.0-jar-with-dependencies.jar"
    )


def test_airflow_test_structure(dagbag):
    dag = dagbag.dags["airflow-test"]
    assert sorted(t.task_id for t in dag.tasks) == ["print_date", "sleep", "templated"]
    assert dag.get_task("print_date").upstream_task_ids == set()
    assert dag.get_task("sleep").upstream_task_ids == {"print_date"}
    assert dag.get_task("templated").upstream_task_ids == {"print_date"}
    assert dag.get_task("print_date").retries == 1
    assert dag.get_task("sleep").retries == 3
    assert dag.get_task("templated").retries == 1
    assert dag.get_task("print_date").bash_command == "date"
    assert dag.get_task("sleep").bash_command == "sleep 5"


def test_templated_command_renders(dagbag):
    task = dagbag.dags["airflow-test"].get_task("templated")
    context = {"ds": "2024-01-01", "macros": macros, "params": task.params}
    rendered = task.render_template(task.bash_command, context)
    lines = [line.strip() for line in rendered.splitlines() if line.strip()]
    assert lines == [
        'echo "2024-01-01"',
        'echo "2024-01-08"',
        'echo "Parameter I passed in"',
    ] * 5
