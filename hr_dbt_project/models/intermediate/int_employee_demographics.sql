with stg as (
    select
        *
    from {{ ref('stg_hr_data') }}
)

select
    employee_id,
    age,
    gender,
    marital_status,
    education_field,
    education_level,
    distance_from_home,
    case 
        when education_level >= 4 and job_level <= 2 then true 
        else false 
    end as is_overqualified
from stg