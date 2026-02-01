import boto3
import logging
from typing import Dict, Any
from botocore.exceptions import ClientError
from src.core.config import settings
from src.core.interfaces.storage import IStorageService

logger = logging.getLogger(__name__)

class S3Service(IStorageService):
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            endpoint_url=settings.S3_ENDPOINT_URL,
            aws_access_key_id=settings.S3_ACCESS_KEY,
            aws_secret_access_key=settings.S3_SECRET_KEY
        )

    def download_model(self, destination_path: str) -> Dict[str, Any]:
        bucket = settings.S3_BUCKET_NAME
        key = settings.MODEL_PATH_S3 
        
        try:
            logger.info(f"Attempting to download model from s3://{bucket}/{key}...")
            
            head = self.s3_client.head_object(Bucket=bucket, Key=key)
            metadata = head.get('Metadata', {})

            self.s3_client.download_file(bucket, key, destination_path)
            
            logger.info(f"Model downloaded successfully. Version: {metadata.get('created_at', 'unknown')}")
            return metadata
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == "404" or error_code == 'NoSuchKey':
                logger.critical(
                    f"MODEL NOT FOUND at 's3://{bucket}/{key}'. "
                    f"Hint: Did you run the 'prod_churn_pipeline' DAG in Airflow? "
                    f"The API cannot start without a trained model."
                )
            else:
                logger.error(f"S3 Error: {e}")
            
            raise e