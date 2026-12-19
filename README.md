# Airflow Tutorial
This tutorial walks you through some of the fundamental Airflow concepts, objects, and their usage while writing your first pipeline.

The DAGs in `simple-example/` target Airflow 3 (3.4).

## Basic Knowledge
1. [Quick Start](https://airflow.apache.org/docs/apache-airflow/stable/start.html)
2. [Installation](https://airflow.apache.org/docs/apache-airflow/stable/installation/index.html)
3. [Implementation](https://airflow.apache.org/docs/apache-airflow/stable/tutorial/fundamentals.html)

## Run the check
Docker is all you need:

```sh
./check
```

It runs in a container (Airflow image pinned by digest), loads the DAGs with a `DagBag` and runs the tests in `tests/`. Downloads are kept in the `tutorial-cache` Docker volume. CI runs the same command on pushes to `master` and on pull requests.

## Try a DAG locally
```sh
docker run --rm -it -p 8080:8080 -v "$PWD/simple-example":/opt/airflow/dags \
  apache/airflow@sha256:a8d9d19c563c768b2bc605ef26440f28a9164ea886064e99c599b057432ff572 standalone
```

Open http://localhost:8080 (the admin password is printed in the logs), or run one DAG without the UI:

```sh
docker run --rm -v "$PWD/simple-example":/opt/airflow/dags \
  apache/airflow@sha256:a8d9d19c563c768b2bc605ef26440f28a9164ea886064e99c599b057432ff572 \
  bash -c 'airflow db migrate >/dev/null 2>&1 && airflow dags test airflow-test'
```

## Behavior changes in Airflow 3
- **Catchup is off.** Airflow 3 defaults `catchup` to `False`. The 2017 DAGs relied on the old default (`True`), so with a `start_date` of 2017-12-12 they would backfill every daily run since then. Now only the latest interval runs. Pass `catchup=True` to the `DAG` to get the old behavior.
- **Imports and arguments.** `BashOperator` comes from `airflow.providers.standard.operators.bash`, `DAG` from `airflow.sdk`, and `schedule_interval` became `schedule`. The schedule itself is unchanged (daily).
- **Email arguments.** `airflow-test` no longer sets `email`, `email_on_failure` and `email_on_retry`; Airflow 3 deprecates them in favor of `SmtpNotifier`, and both switches were off, so no mail was ever sent.
