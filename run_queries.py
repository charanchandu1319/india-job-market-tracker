import sqlite3
from pathlib import Path

import pandas as pd

DATA = Path(r"D:\India_Job_Market_Analysis\Data")
OUT = DATA / "query_output"
OUT.mkdir(exist_ok=True)

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

ROLE_GROUP = """
    CASE
        WHEN job_title_short IN ('Data Analyst', 'Senior Data Analyst') THEN 'Data Analyst'
        WHEN job_title_short IN ('Data Engineer', 'Senior Data Engineer') THEN 'Data Engineer'
        WHEN job_title_short IN ('Data Scientist', 'Senior Data Scientist') THEN 'Data Scientist'
        WHEN job_title_short = 'Business Analyst' THEN 'Business Analyst'
    END
"""

QUERIES = {
    # 1. Most in-demand skills overall
    "1_top_skills_overall": """
        SELECT skill,
               COUNT(*) AS job_count,
               ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM jobs WHERE has_skills = 1), 1) AS pct_of_jobs
        FROM job_skills
        GROUP BY skill
        ORDER BY job_count DESC
        LIMIT 15
    """,

    # 2. Top 10 skills for each target role
    "2_top_skills_by_role": f"""
        WITH j AS (
            SELECT job_id, {ROLE_GROUP} AS role_group
            FROM jobs WHERE has_skills = 1
        ),
        totals AS (
            SELECT role_group, COUNT(*) AS total_jobs
            FROM j WHERE role_group IS NOT NULL
            GROUP BY role_group
        ),
        counts AS (
            SELECT j.role_group, s.skill, COUNT(*) AS job_count
            FROM j JOIN job_skills s ON s.job_id = j.job_id
            WHERE j.role_group IS NOT NULL
            GROUP BY j.role_group, s.skill
        ),
        ranked AS (
            SELECT c.role_group, c.skill, c.job_count,
                   ROUND(100.0 * c.job_count / t.total_jobs, 1) AS pct_of_jobs,
                   ROW_NUMBER() OVER (PARTITION BY c.role_group ORDER BY c.job_count DESC) AS rnk
            FROM counts c JOIN totals t ON t.role_group = c.role_group
        )
        SELECT * FROM ranked WHERE rnk <= 10 ORDER BY role_group, rnk
    """,

    # 3. Top 5 skills in each major city
    "3_top_skills_by_city": """
        WITH j AS (
            SELECT job_id, city FROM jobs
            WHERE has_skills = 1
              AND city IN ('Bengaluru','Hyderabad','Pune','Chennai','Mumbai','Gurugram','Delhi','Noida')
        ),
        totals AS (SELECT city, COUNT(*) AS total_jobs FROM j GROUP BY city),
        counts AS (
            SELECT j.city, s.skill, COUNT(*) AS job_count
            FROM j JOIN job_skills s ON s.job_id = j.job_id
            GROUP BY j.city, s.skill
        ),
        ranked AS (
            SELECT c.city, c.skill, c.job_count,
                   ROUND(100.0 * c.job_count / t.total_jobs, 1) AS pct_of_jobs,
                   ROW_NUMBER() OVER (PARTITION BY c.city ORDER BY c.job_count DESC) AS rnk
            FROM counts c JOIN totals t ON t.city = c.city
        )
        SELECT * FROM ranked WHERE rnk <= 5 ORDER BY city, rnk
    """,

    # 4. Share of remote jobs by role
    "4_remote_share_by_role": f"""
        SELECT {ROLE_GROUP} AS role_group,
               COUNT(*) AS total_jobs,
               SUM(job_work_from_home) AS remote_jobs,
               ROUND(100.0 * SUM(job_work_from_home) / COUNT(*), 1) AS remote_pct
        FROM jobs
        WHERE {ROLE_GROUP} IS NOT NULL
        GROUP BY role_group
        ORDER BY total_jobs DESC
    """,

    # 5. Postings per month
    "5_monthly_postings": """
        SELECT posted_month, COUNT(*) AS postings
        FROM jobs
        GROUP BY posted_month
        ORDER BY posted_month
    """,

    # 6. Top hiring companies
    "6_top_companies": """
        SELECT company_name, COUNT(*) AS postings
        FROM jobs
        WHERE company_name <> 'Unknown'
        GROUP BY company_name
        ORDER BY postings DESC
        LIMIT 15
    """,
}

with sqlite3.connect(DATA / "india_jobs.db") as conn:
    for name, sql in QUERIES.items():
        result = pd.read_sql_query(sql, conn)
        result.to_csv(OUT / f"{name}.csv", index=False)
        print(f"\n=== {name} ===")
        print(result.to_string(index=False))

print("\nSaved CSVs to:", OUT)