from datetime import datetime
import os
import time
import logging
import pandas as pd
import boto3
from io import BytesIO
from uuid import uuid4
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from botocore.exceptions import EndpointConnectionError, ConnectionError

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class S3Producer:
    def __init__(
        self,
        endpoint_url: str,
        aws_access_key_id: str,
        aws_secret_access_key: str,
        bucket_name: str,
        region_name: str = 'us-east-1',
    ):
        self.client = boto3.client(
            's3',
            endpoint_url=endpoint_url,
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            region_name=region_name
        )
        self.bucket_name = bucket_name

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((EndpointConnectionError, ConnectionError)),
        reraise=True
    )
    def create_bucket_if_not_exists(self):
        try:
            self.client.head_bucket(Bucket=self.bucket_name)
            logger.info(f'Bucket {self.bucket_name} already exists')
        except self.client.exceptions.ClientError as e:
            error_code = e.response.get('Error', {}).get('Code')
            if error_code == '404':
                logger.info(f'Bucket {self.bucket_name} not found. Creating...')
                self.client.create_bucket(Bucket=self.bucket_name)
                logger.info(f'Bucket {self.bucket_name} created')
            else:

                raise

    def upload_batch(self, batch: pd.DataFrame, file_key: str): 
        try:
            csv_buffer = batch.to_csv(index=False).encode('utf-8')
            with BytesIO(csv_buffer) as buf:
                self.client.upload_fileobj(
                    Fileobj=buf,
                    Bucket=self.bucket_name,
                    Key=file_key
                )
            logger.info(f'Successfully uploaded: {file_key}')
        except Exception as e:
            logger.error(f'Critical error during upload: {e}')
        
    def stream(self, df_source_path: str, batch_sz: int = 100):
        if not os.path.exists(df_source_path):
            logger.error(f"Source file not found: {df_source_path}")
            return

        df = pd.read_csv(df_source_path)
        logger.info(f"Starting stream... {len(df)} records loaded.")
        
        while True:
            df_shuffled = df.sample(frac=1).reset_index(drop=True)
            for i in range(0, len(df_shuffled), batch_sz):
                batch = df_shuffled.iloc[i : i + batch_sz]
                

                now = datetime.now()
                partition_path = now.strftime("year=%Y/month=%m/day=%d")
                file_key = f"ingest/{partition_path}/batch_{uuid4()}.csv"
                
                self.upload_batch(batch, file_key=file_key)
                

                time.sleep(15) 

def load_s3_cfg() -> dict:
    user = os.getenv("S3_ACCESS_KEY", "minioadmin")
    password = os.getenv("S3_SECRET_KEY", "minioadmin")
    host = os.getenv("S3_HOST", "localhost") 
    port = os.getenv("S3_PORT", "9000")
    
    endpoint_url = f"http://{host}:{port}"
    
    return {
        "endpoint_url": endpoint_url,
        "aws_access_key_id": user,
        "aws_secret_access_key": password,
        "bucket_name": os.getenv("S3_BUCKET_NAME", "hr-data"),
    }

if __name__ == '__main__':
    cfg = load_s3_cfg()
    producer = S3Producer(**cfg)
    
    try:
        producer.create_bucket_if_not_exists()
        producer.stream("data/hr_data.csv", batch_sz=50)
    except KeyboardInterrupt:
        logger.info("Producer stopped by user")
    except Exception as e:
        logger.exception(f"Unexpected crash: {e}")