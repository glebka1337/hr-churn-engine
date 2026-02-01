from pydantic import BaseModel, ConfigDict, Field
from enum import Enum
from typing import Optional

class BusinessTravel(str, Enum):
    travel_rarely = "Travel_Rarely"
    travel_frequently = "Travel_Frequently"
    non_travel = "Non-Travel"

class Department(str, Enum):
    sales = "Sales"
    rnd = "Research & Development"
    hr = "Human Resources"

class EducationField(str, Enum):
    life_sciences = "Life Sciences"
    medical = "Medical"
    marketing = "Marketing"
    technical_degree = "Technical Degree"
    hr = "Human Resources"
    other = "Other"

class Gender(str, Enum):
    male = "Male"
    female = "Female"

class JobRole(str, Enum):
    sales_exec = "Sales Executive"
    research_scientist = "Research Scientist"
    lab_tech = "Laboratory Technician"
    manager = "Manager"
    healthcare_rep = "Healthcare Representative"
    manufacturing_dir = "Manufacturing Director"
    sales_rep = "Sales Representative"
    research_dir = "Research Director"
    hr = "Human Resources"

class MaritalStatus(str, Enum):
    single = "Single"
    married = "Married"
    divorced = "Divorced"

class OverTime(str, Enum):
    yes = "Yes"
    no = "No"
    
class EmployeeFeatures(BaseModel):
    business_travel: BusinessTravel
    department: Department
    education_field: EducationField
    gender: Gender
    job_role: JobRole
    marital_status: MaritalStatus
    over_time: OverTime
    age: int = Field(..., gt=18, lt=100)
    daily_rate: int
    distance_from_home: int
    education_level: int = Field(..., alias="education")
    environment_satisfaction: int
    hourly_rate: int
    job_involvement: int
    job_level: int
    job_satisfaction: int
    monthly_income: int
    monthly_rate: int
    num_companies_worked: int
    percent_salary_hike: int
    performance_rating: int
    relationship_satisfaction: int
    standard_hours: int = 80
    stock_option_level: int
    total_working_years: int
    training_times_last_year: int
    work_life_balance: int
    years_at_company: int
    years_in_current_role: int
    years_since_last_promotion: int
    years_with_curr_manager: int
    model_config = ConfigDict(
        use_enum_values=True,
        populate_by_name=True
    )
        
class PredictionResponse(BaseModel):
    is_attrition: int
    probability: float
    model_version: str