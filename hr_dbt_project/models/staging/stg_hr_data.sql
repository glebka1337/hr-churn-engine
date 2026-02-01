with source as (
    select * from {{ source('hr_source', 'raw_hr_data') }}
),

renamed as (
    select
        "EmployeeNumber" as employee_id,
        "BusinessTravel" as business_travel,
        "Department" as department,
        "EducationField" as education_field,
        "Gender" as gender,
        "JobRole" as job_role,
        "MaritalStatus" as marital_status,
        "OverTime" as over_time,
        "Age" as age,
        "DailyRate" as daily_rate,
        "DistanceFromHome" as distance_from_home,
        "Education" as education_level,
        "EnvironmentSatisfaction" as environment_satisfaction,
        "HourlyRate" as hourly_rate,
        "JobInvolvement" as job_involvement,
        "JobLevel" as job_level,
        "JobSatisfaction" as job_satisfaction,
        "MonthlyIncome" as monthly_income,
        "MonthlyRate" as monthly_rate,
        "NumCompaniesWorked" as num_companies_worked,
        "PercentSalaryHike" as percent_salary_hike,
        "PerformanceRating" as performance_rating,
        "RelationshipSatisfaction" as relationship_satisfaction,
        "StandardHours" as standard_hours,
        "StockOptionLevel" as stock_option_level,
        "TotalWorkingYears" as total_working_years,
        "TrainingTimesLastYear" as training_times_last_year,
        "WorkLifeBalance" as work_life_balance,
        "YearsAtCompany" as years_at_company,
        "YearsInCurrentRole" as years_in_current_role,
        "YearsSinceLastPromotion" as years_since_last_promotion,
        "YearsWithCurrManager" as years_with_curr_manager,
        case 
            when "Attrition" = 'Yes' then 1 
            else 0 
        end as is_attrition
    from source
)

select * from renamed