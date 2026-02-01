{{
    config(
        materialized='table',
        alias='department_attrition_metrics',
        pre_hook=[
            "{% set relation = adapter.get_relation(this.database, this.schema, this.table) %}
             {% if relation is not none %}
                {% do adapter.drop_relation(relation) %}
             {% endif %}"
        ]
    )
}}

with base as (
    select * from {{ ref('mart_ml_features') }}
)

select
    department,
    job_role,
    count(employee_id) as total_employees,
    sum(is_attrition) as attrition_count,
    round(
        (sum(is_attrition)::numeric / count(employee_id) * 100), 2
    ) as attrition_rate_percent,
    round(avg(monthly_income), 2) as avg_income,
    round(avg(work_life_balance), 2) as avg_work_life_balance,
    round(avg(years_at_company), 2) as avg_years_at_company
from base
group by 1, 2
order by 1, 2