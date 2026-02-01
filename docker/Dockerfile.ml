FROM python:3.10-slim

WORKDIR /app

COPY requirements_ml.txt .
RUN pip install --no-cache-dir -r requirements_ml.txt

COPY ml_scripts/ /app/ml_scripts/
RUN mkdir -p /app/models

ENTRYPOINT ["python"]