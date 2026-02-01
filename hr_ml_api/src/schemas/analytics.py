from pydantic import BaseModel, ConfigDict

class DepartmentAttritionMetric(BaseModel):
    department: str
    job_role: str
    total_employees: int
    attrition_count: int
    attrition_rate_percent: float
    avg_income: float
    avg_work_life_balance: float
    avg_years_at_company: float

    model_config = ConfigDict(from_attributes=True)
