# HR Churn Engine

A production-grade ML system for predicting employee churn. This project demonstrates a complete MLOps pipeline including data ingestion, transformation (DBT), model training (Airflow), and serving (FastAPI).

## Architecture

The system is composed of several Dockerized services:

-   **Airflow**: Orchestrates the ML pipeline (Ingest -> DBT -> Train -> Metadata Store).
-   **Postgres**: Primary data warehouse.
-   **MinIO**: S3-compatible object storage for data lakes and model artifacts.
-   **FastAPI (HR ML API)**: Serves the model predictions and analytics.
-   **Redis**: Caching layer for the API.

## Setup & Installation

### Prerequisites
-   Docker & Docker Compose

### Quick Start
1.  Clone the repository.
2.  Copy the example environment file:
    ```bash
    cp .env.example .env
    ```
3.  Start the infrastructure:
    ```bash
    docker-compose up -d --build
    ```
4.  Access the services:
    -   **Airflow**: [http://localhost:8080](http://localhost:8080) (user/pass: `airflow`/`airflow`)
    -   **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
    -   **MinIO Console**: [http://localhost:9001](http://localhost:9001)

## API Endpoints

### Machine Learning
-   `POST /api/v1/ml/predict`: Get churn probability for an employee.

### Analytics
-   `GET /api/v1/analytics/stats/departments`: Get aggregated attrition metrics per department (Cached).

## Development Features

-   **Clean Architecture**: The API follows strict clean architecture (Interfaces -> Infra -> Service -> Router).
-   **Robust Error Handling**: Global exception handlers ensure consistent HTTP responses.
-   **Caching**: Redis is used to cache expensive analytical queries.
-   **Type Safety**: 100% Type hinted code base.

## Testing

Run endpoints tests:
```bash
poetry run python -m unittest discover hr_ml_api/tests
```

## Notes

-   The setup uses **Docker-in-Docker** (via `docker-socket-proxy`) to allow Airflow to spawn sibling containers for isolated DBT and ML tasks.
-   Ensure your `.env` credentials match your local setup if you change defaults.
- Poetry is used for local development (type checking, linting, etc, but not for production).
- Original dataset is available [here](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset).