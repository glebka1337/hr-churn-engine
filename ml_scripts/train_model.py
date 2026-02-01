import io
import os
import logging
import pickle
import time
import boto3
import pandas as pd
from sqlalchemy import create_engine
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def train():
    logger.info("Starting ML Pipeline execution")

    # --- Database Config ---
    pg_user = os.getenv('POSTGRES_USER')
    pg_pass = os.getenv('POSTGRES_PASSWORD')
    pg_host = os.getenv('POSTGRES_HOST')
    pg_db   = os.getenv('HR_DB_NAME')
    table_name = os.getenv('HR_MART_TABLE_NAME')
    schema_name = os.getenv('DBT_SCHEMA_MARTS')

    # --- S3 Config ---
    s3_endpoint = os.getenv('S3_ENDPOINT_URL')
    s3_access_key = os.getenv('S3_ACCESS_KEY')
    s3_secret_key = os.getenv('S3_SECRET_KEY')
    s3_bucket = os.getenv('S3_BUCKET_NAME')
    
    # Check DB Vars
    if not all([pg_user, pg_pass, pg_host, pg_db, table_name, schema_name]):
        logger.critical("Missing required environment variables for DB connection")
        raise ValueError("Database environment variables missing")

    # Check S3 Vars
    if not all([s3_endpoint, s3_access_key, s3_secret_key, s3_bucket]):
        logger.critical("Missing required environment variables for S3 connection")
        raise ValueError("S3 environment variables missing")

    db_url = f"postgresql://{pg_user}:{pg_pass}@{pg_host}:5432/{pg_db}"
    
    # 1. Load Data
    try:
        engine = create_engine(db_url)
        logger.info(f"Connecting to database at {pg_host}...")
        
        query = f"SELECT * FROM {schema_name}.{table_name}"
        df = pd.read_sql(query, engine)
        logger.info(f"Dataset loaded successfully. Shape: {df.shape}")
        
    except Exception as e:
        logger.error(f"Failed to load data from database: {e}")
        raise e

    # 2. Preprocessing & Pipeline Definition
    X = df.drop(columns=['is_attrition', 'employee_id'], errors='ignore')
    y = df['is_attrition']

    cat_cols = X.select_dtypes(include=['object', 'string']).columns.tolist()
    num_cols = X.select_dtypes(include=['int64', 'float64']).columns.tolist()

    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), num_cols),
            ('cat', OneHotEncoder(drop='first', handle_unknown='ignore'), cat_cols)
        ])

    model_pipeline = ImbPipeline(steps=[
        ('preprocessor', preprocessor),
        ('smote', SMOTE(random_state=42)),
        ('classifier', RandomForestClassifier(
            n_estimators=200,
            max_depth=8,
            class_weight='balanced',
            random_state=42,
            n_jobs=-1
        ))
    ])

    # 3. Training
    logger.info("Splitting data and starting training...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    model_pipeline.fit(X_train, y_train)
    logger.info("Model training completed")

    # 4. Evaluation
    y_pred = model_pipeline.predict(X_test)
    y_prob = model_pipeline.predict_proba(X_test)[:, 1]
    
    roc = roc_auc_score(y_test, y_prob)
    report = classification_report(y_test, y_pred)
    
    logger.info(f"ROC-AUC Score: {roc:.3f}")
    logger.info(f"Classification Report:\n{report}")

    # 5. Upload to S3
    try:
        logger.info("Initializing S3 Client...")
        s3_client = boto3.client(
            's3',
            endpoint_url=s3_endpoint,
            aws_access_key_id=s3_access_key,
            aws_secret_access_key=s3_secret_key
        )

        logger.info(f"Uploading model to bucket: {s3_bucket}")

        model_bytes = pickle.dumps(model_pipeline)
        
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        latest_key = os.getenv('MODEL_ARTIFACT_KEY', 'models/prod/churn_model_latest.pkl')
        archive_key = f'models/archive/churn_model_{timestamp}.pkl'
        
        extra_args = {
            'Metadata': {
                'roc_auc': str(round(roc, 4)),
                'created_at': timestamp,
                'project_version': 'v1.0.0' 
            }
        }
        
        logger.info(f"Uploading to archive: {archive_key}")
        s3_client.upload_fileobj(
            Fileobj=io.BytesIO(model_bytes),
            Bucket=s3_bucket,
            Key=archive_key,
            ExtraArgs=extra_args
        )
        logger.info(f"Saved archival version: {archive_key}")
        
        logger.info(f"Uploading to prod: {latest_key}")
        s3_client.upload_fileobj(
            Fileobj=io.BytesIO(model_bytes), 
            Bucket=s3_bucket,
            Key=latest_key,
            ExtraArgs=extra_args
        )
        logger.info(f"Updated production version: {latest_key}")
        
        logger.info(f"SUCCESS! Model deployed to S3 with AUC={roc:.3f}")

    except Exception as e:
        logger.error(f"Failed to save model to S3: {e}")
        raise e

if __name__ == "__main__":
    train()