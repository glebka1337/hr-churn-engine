from airflow import DAG
from airflow.models import Variable
from airflow.hooks.base import BaseHook
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.utils.dates import days_ago

DAG_ID = 'analytics_dashboard_pipeline'

NETWORK_NAME = Variable.get("DOCKER_NETWORK", default_var="hr_engine_net")
DBT_IMAGE = Variable.get("DBT_IMAGE")
DOCKER_URL = Variable.get("DOCKER_HOST_URL", default_var="tcp://docker-proxy:2375")
DBT_SCHEMA = Variable.get("DBT_SCHEMA_MARTS", default_var="hr_marts")

with DAG(
    DAG_ID,
    schedule_interval='0 6 * * *', 
    start_date=days_ago(1),
    catchup=False,
    tags=['analytics', 'dbt', 'dashboard']
) as dag:

    pg_conn = BaseHook.get_connection("POSTGRES_APP")

    build_dashboard = DockerOperator(
        task_id='build_dashboard_marts',
        image=DBT_IMAGE,
        api_version='auto',
        auto_remove='success',
        network_mode=NETWORK_NAME,
        docker_url=DOCKER_URL,
        command='build --full-refresh --select mart_hr_dashboard',
        environment={
            'POSTGRES_HOST': pg_conn.host,
            'POSTGRES_USER': pg_conn.login,
            'POSTGRES_PASSWORD': pg_conn.password,
            'POSTGRES_PORT': str(pg_conn.port),
            'HR_DB_NAME': pg_conn.schema,
            'DBT_SCHEMA_MARTS': DBT_SCHEMA,
            'PYTHONUNBUFFERED': '1'
        },
        mount_tmp_dir=False
    )

    build_dashboard