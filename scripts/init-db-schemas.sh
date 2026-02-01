#!/bin/bash
set -e
set -u

function create_database() {
    local database=$1
    echo "  Checking if database '$database' exists..."

    local exists=$(psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -tAc "SELECT 1 FROM pg_database WHERE datname='${database}'")

    if [ "$exists" != '1' ]; then
        echo "  Database '$database' does not exist. Creating..."
    
        psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
            CREATE DATABASE "$database";
            GRANT ALL PRIVILEGES ON DATABASE "$database" TO "$POSTGRES_USER";
EOSQL
        echo "  Database '$database' created successfully."
    else
        echo "  Database '$database' already exists. Skipping creation."
    fi
}

if [ -n "$AIRFLOW_DB_NAME" ]; then
    create_database "$AIRFLOW_DB_NAME"
fi

if [ -n "$HR_DB_NAME" ]; then
    create_database "$HR_DB_NAME"
fi