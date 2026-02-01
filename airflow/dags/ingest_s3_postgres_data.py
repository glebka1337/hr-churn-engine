from tempfile import NamedTemporaryFile
import pendulum
from datetime import datetime, timedelta
from airflow.decorators import dag, task
from airflow.providers.amazon.aws.hooks.s3 import S3Hook
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.models import Variable
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from types_boto3_s3 import S3Client
   

# === CONFIG ===
POSTGRES_CONN_ID = 'POSTGRES_APP'
AWS_CONN_ID = 'MINIO_S3'

logger = logging.getLogger(__name__)

@dag(
    dag_id='ingest_hr_data_s3_postgres',
    schedule=timedelta(minutes=5),
    catchup=False,
    start_date=pendulum.datetime(2026, 1, 1, tz='UTC'),
    default_args={
        'retries': 2,
        'retry_delay': timedelta(minutes=1),
        'execution_timeout': timedelta(minutes=30),
    },
    tags=['hr', 'ingestion', 's3', 'postgres']
)
def ingest_hr_data_s3_postgres():
        
    @task(task_id='ensure_s3_bucket_exists')
    def ensure_s3_bucket_exists():
        S3_BUCKET_NAME = Variable.get('HR_BUCKET_NAME')
        logger.info(f'Trying to create a bucket: name={S3_BUCKET_NAME}...')
        s3_hook = S3Hook(aws_conn_id=AWS_CONN_ID)
        s3_client: S3Client = s3_hook.get_conn() # type: ignore
        try:
            s3_client.create_bucket(Bucket=S3_BUCKET_NAME)
            logger.info(f'Bucket created successfully!')
        except (s3_client.exceptions.BucketAlreadyExists, s3_client.exceptions.BucketAlreadyOwnedByYou):
            logger.info(f'Bucket already exists')
        except Exception as e:
            logger.error(f'Something went wrong during creation of bucket: {e}')
            raise e
            
    
    @task(task_id='ensure_table_exists')
    def ensure_postgres_table_exists():
        HR_RAW_TABLE_NAME = Variable.get('HR_RAW_TABLE_NAME')
        pg_hook: PostgresHook = PostgresHook(postgres_conn_id=POSTGRES_CONN_ID)
        logger.info(f'Creating table if not exists...')
        
        # Read SQL from file
        import os
        dag_folder = os.path.dirname(os.path.abspath(__file__))
        sql_file_path = os.path.join(dag_folder, 'sql', 'create_raw_table.sql')
        
        with open(sql_file_path, 'r') as f:
            create_table_sql = f.read()
            
        # Replace template placeholder
        create_table_sql = create_table_sql.replace('{{ params.table_name }}', HR_RAW_TABLE_NAME)

        pg_hook.run(sql=create_table_sql)
        
        # ensure table is created
        ensure_sql = f"""
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_name = '{HR_RAW_TABLE_NAME}'
            )
        """
        
        table_exists = pg_hook.get_first(ensure_sql)[0]
        
        if table_exists:
            logger.info(f'Table created or exists.')
        else:
            raise RuntimeError(f'Table {HR_RAW_TABLE_NAME} was not created successfully!')
        
    @task(task_id='ingest')
    def ingest():
        S3_BUCKET_NAME = Variable.get('HR_BUCKET_NAME')
        HR_RAW_TABLE_NAME = Variable.get('HR_RAW_TABLE_NAME')
        POSTGRES_CONN_ID = 'POSTGRES_APP'
        
        s3_hook: S3Hook = S3Hook(aws_conn_id=AWS_CONN_ID)
        pg_hook: PostgresHook = PostgresHook(postgres_conn_id=POSTGRES_CONN_ID)
        
        # prefix
        current_date = datetime.now()
        current_date = current_date.strftime("year=%Y/month=%m/day=%d")
        prefix = f'ingest/{current_date}'
        
        # file keys in bucket
        keys = s3_hook.list_keys(bucket_name=S3_BUCKET_NAME, prefix=prefix)
        
        if not keys:
            logger.info(f'No files were found.')
            return
        
        # get s3 client
        s3_client: S3Client = s3_hook.get_conn()  # type: ignore
        
        processed_cnt = 0
        err_map = {}
        
        for key in keys:
            try:                
                with NamedTemporaryFile(
                    mode='w+b',
                    suffix='.csv',
                    delete=True
                ) as tmp_file:
                    
                    s3_client.download_fileobj(
                        Bucket=S3_BUCKET_NAME,
                        Key=key,
                        Fileobj=tmp_file
                    )
                    
                    tmp_file.flush()
                    tmp_file.seek(0)
                    copy_sql = f"""
                        COPY {HR_RAW_TABLE_NAME}
                        FROM STDIN WITH CSV HEADER
                    """
                    
                    pg_hook.copy_expert(copy_sql, tmp_file.name)
                    
                    # move out s3 file to processed folder
                    src_key = key
                    dest_key = src_key.replace('ingest/', 'processed/')
                    
                    s3_client.copy_object(
                        CopySource={
                            "Bucket": S3_BUCKET_NAME,
                            "Key": src_key,
                        },
                        Bucket=S3_BUCKET_NAME,
                        Key=dest_key
                    )
                    
                    # delete processed file
                    s3_client.delete_object(
                        Bucket=S3_BUCKET_NAME,
                        Key=src_key
                    )
                    processed_cnt += 1
                    
            except Exception as e:
                logger.error(f'Something went wrong during loading: key={key}, err={e}')
                err_map[key] = str(e)
                continue
                
        
        return {
            'processed_cnt': processed_cnt,
            'errors': err_map,
        }
    
    table_ready = ensure_postgres_table_exists()
    bucket_created = ensure_s3_bucket_exists()
    process_result = ingest()
    
    table_ready >> bucket_created >> process_result

dag = ingest_hr_data_s3_postgres()