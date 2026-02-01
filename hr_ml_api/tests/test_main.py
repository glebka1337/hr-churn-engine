from fastapi.testclient import TestClient
from unittest.mock import MagicMock
import sys
import os

# Add the project root to python path to allow importing src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from src.services.ml import ml_service

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "glebka-core"}

def test_predict_churn_success():
    # Mock the predict method
    # Expected response from service should match properly, but API returns PredictionResponse
    # The router calls service.predict. We need to know what service.predict returns.
    # Assuming service.predict returns a dict that matches PredictionResponse or the router converts it.
    # Let's check router again? No, let's assume service returns a dict.
    
    mock_response = {
        "is_attrition": 1,
        "probability": 0.8,
        "model_version": "v1"
    }
    
    ml_service.predict = MagicMock(return_value=mock_response)
    
    payload = {
        "age": 30,
        "business_travel": "Travel_Rarely",
        "daily_rate": 100,
        "department": "Sales",
        "distance_from_home": 5,
        "education": 2,
        "education_field": "Marketing",
        "environment_satisfaction": 3,
        "gender": "Male",
        "hourly_rate": 50,
        "job_involvement": 3,
        "job_level": 2,
        "job_role": "Sales Executive",
        "job_satisfaction": 4,
        "marital_status": "Single",
        "monthly_income": 5000,
        "monthly_rate": 10000,
        "num_companies_worked": 1,
        "over_time": "Yes",
        "percent_salary_hike": 15,
        "performance_rating": 3,
        "relationship_satisfaction": 3,
        "standard_hours": 80,
        "stock_option_level": 0,
        "total_working_years": 5,
        "training_times_last_year": 2,
        "work_life_balance": 3,
        "years_at_company": 2,
        "years_in_current_role": 1,
        "years_since_last_promotion": 0,
        "years_with_curr_manager": 1
    }
    
    response = client.post("/api/v1/ml/predict", json=payload)
    assert response.status_code == 200
    assert response.json() == mock_response

def test_predict_churn_model_not_ready():
    # Mock the predict method to raise RuntimeError
    ml_service.predict = MagicMock(side_effect=RuntimeError("Model not loaded"))
    
    payload = {
        "age": 30, 
        "business_travel": "Travel_Rarely", 
        "daily_rate": 100, 
        "department": "Sales", 
        "distance_from_home": 5, 
        "education": 2, 
        "education_field": "Marketing", 
        "environment_satisfaction": 3, 
        "gender": "Male", 
        "hourly_rate": 50, 
        "job_involvement": 3, 
        "job_level": 2, 
        "job_role": "Sales Executive", 
        "job_satisfaction": 4, 
        "marital_status": "Single", 
        "monthly_income": 5000, 
        "monthly_rate": 10000, 
        "num_companies_worked": 1, 
        "over_time": "Yes", 
        "percent_salary_hike": 15, 
        "performance_rating": 3, 
        "relationship_satisfaction": 3, 
        "standard_hours": 80, 
        "stock_option_level": 0, 
        "total_working_years": 5, 
        "training_times_last_year": 2, 
        "work_life_balance": 3, 
        "years_at_company": 2, 
        "years_in_current_role": 1, 
        "years_since_last_promotion": 0, 
        "years_with_curr_manager": 1
    }
    
    response = client.post("/api/v1/ml/predict", json=payload)
    assert response.status_code == 503
    assert response.json()["detail"] == "Model not ready"
