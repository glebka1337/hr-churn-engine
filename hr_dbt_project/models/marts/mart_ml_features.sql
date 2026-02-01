{{
    config(
        materialized='table',
        alias=env_var('HR_MART_TABLE_NAME', 'mart_ml_features')
    )
}}

with stg as (
    select * from {{ ref('stg_hr_data') }}
)

select
    employee_id,
    is_attrition,
    business_travel,
    department,
    education_field,
    gender,
    job_role,
    marital_status,
    over_time,
    age,
    daily_rate,
    distance_from_home,
    education_level,
    environment_satisfaction,
    hourly_rate,
    job_involvement,
    job_level,
    job_satisfaction,
    monthly_income,
    monthly_rate,
    num_companies_worked,
    percent_salary_hike,
    performance_rating,
    relationship_satisfaction,
    standard_hours,
    stock_option_level,
    total_working_years,
    training_times_last_year,
    work_life_balance,
    years_at_company,
    years_in_current_role,
    years_since_last_promotion,
    years_with_curr_manager

from stg