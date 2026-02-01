from airflow import DAG
from airflow.models import Variable
from airflow.hooks.base import BaseHook
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.utils.dates import days_ago

with DAG(
    'prod_churn_pipeline',
    schedule_interval='@weekly',
    start_date=days_ago(1),
    catchup=False,
    tags=['prod', 'mlops']
) as dag:

    network_name = Variable.get("DOCKER_NETWORK", default_var="hr_engine_net")
    dbt_image = Variable.get("DBT_IMAGE")
    ml_image = Variable.get("ML_IMAGE")
    s3_model_key = Variable.get("S3_MODEL_KEY", default_var="models/prod/churn_model_latest.pkl")
    docker_url_cfg = Variable.get("DOCKER_HOST_URL", default_var="tcp://docker-proxy:2375")

    pg_conn = BaseHook.get_connection("POSTGRES_APP")
    s3_conn = BaseHook.get_connection("MINIO_S3")

    hr_raw_table = Variable.get("HR_RAW_TABLE_NAME", default_var="raw_hr_data")
    hr_mart_table = Variable.get("HR_MART_TABLE_NAME", default_var="mart_ml_features")
    dbt_schema = Variable.get("DBT_SCHEMA_MARTS", default_var="hr_marts")
    s3_bucket = Variable.get("HR_BUCKET_NAME", default_var="hr-data")

    dbt_build = DockerOperator(
        task_id='dbt_build',
        image=dbt_image,
        api_version='auto',
        auto_remove='success',
        network_mode=network_name,
        command='build --select +mart_ml_features',
        environment={
            'POSTGRES_HOST': pg_conn.host,
            'POSTGRES_USER': pg_conn.login,
            'POSTGRES_PASSWORD': pg_conn.password,
            'POSTGRES_PORT': str(pg_conn.port),
            'HR_DB_NAME': pg_conn.schema,
            'HR_RAW_TABLE_NAME': hr_raw_table,
            'HR_MART_TABLE_NAME': hr_mart_table,
            'DBT_SCHEMA_MARTS': dbt_schema,
        },
        docker_url=docker_url_cfg
    )

    train_model = DockerOperator(
        task_id='train_model',
        image=ml_image,
        api_version='auto',
        auto_remove='success',
        network_mode=network_name,
        command='/app/ml_scripts/train_model.py',
        mount_tmp_dir=False,
        environment={
            'POSTGRES_HOST': pg_conn.host,
            'POSTGRES_USER': pg_conn.login,
            'POSTGRES_PASSWORD': pg_conn.password,
            'POSTGRES_PORT': str(pg_conn.port),
            'HR_DB_NAME': pg_conn.schema,
            'HR_MART_TABLE_NAME': hr_mart_table,
            'DBT_SCHEMA_MARTS': dbt_schema,
            'S3_ENDPOINT_URL': s3_conn.extra_dejson.get('endpoint_url'),
            'S3_ACCESS_KEY': s3_conn.login,
            'S3_SECRET_KEY': s3_conn.password,
            'S3_BUCKET_NAME': s3_bucket,
            'MODEL_ARTIFACT_KEY': s3_model_key,
            'PYTHONUNBUFFERED': '1'
        },
        docker_url=docker_url_cfg,
    )

    dbt_build >> train_model