with stg as (
    select * from {{ ref('stg_hr_data') }}
)

select
    employee_id,
    department,
    job_role,
    job_level,
    monthly_income,
    percent_salary_hike,
    over_time,
    total_working_years,
    years_at_company,
    is_attrition, 
    ntile(4) over (partition by job_role order by monthly_income) as salary_quartile_by_role
from stg