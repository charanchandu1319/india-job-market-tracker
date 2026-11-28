import ast
import sqlite3
from pathlib import Path

import pandas as pd

DATA = Path(r"D:\India_Job_Market_Analysis\Data")

df = pd.read_csv(DATA / "india_jobs.csv")
print("Loaded:", df.shape)

# 1. Remove duplicate postings
before = len(df)
df = df.drop_duplicates().reset_index(drop=True)
print(f"Removed {before - len(df)} duplicate rows")

# 2. Dates
df["job_posted_date"] = pd.to_datetime(df["job_posted_date"], errors="coerce")
df["posted_month"] = df["job_posted_date"].dt.strftime("%Y-%m")

# 3. Clean city
CITY_FIXES = {
    "Bangalore": "Bengaluru",
    "Gurgaon": "Gurugram",
    "Bombay": "Mumbai",
    "Madras": "Chennai",
    "Calcutta": "Kolkata",
    "New Delhi": "Delhi",
}

def get_city(loc):
    if pd.isna(loc):
        return "Unspecified"
    first = loc.split(",")[0].strip()
    if first.lower() == "india":
        return "Unspecified"
    if first.lower() == "anywhere":
        return "Remote / Anywhere"
    return CITY_FIXES.get(first, first)

df["city"] = df["job_location"].apply(get_city)

# 4. Clean text columns
df["job_title"] = df["job_title"].str.strip()
df["company_name"] = df["company_name"].str.strip().fillna("Unknown")
df["job_via"] = df["job_via"].str.replace("via ", "", regex=False).str.strip()
df["job_schedule_type"] = df["job_schedule_type"].fillna("Not specified")

# 5. Skills: one row per job-skill pair
def parse_skills(x):
    if pd.isna(x):
        return []
    try:
        return ast.literal_eval(x)
    except (ValueError, SyntaxError):
        return []

df["job_id"] = range(1, len(df) + 1)
df["skill_list"] = df["job_skills"].apply(parse_skills)
df["has_skills"] = df["skill_list"].str.len() > 0

skills = (
    df[["job_id", "skill_list"]]
    .explode("skill_list")
    .dropna()
    .rename(columns={"skill_list": "skill"})
)
skills["skill"] = skills["skill"].str.strip().str.lower()
skills = skills.drop_duplicates()

# 6. Final jobs table
jobs = df[[
    "job_id", "job_title_short", "job_title", "company_name",
    "job_location", "city", "job_via", "job_schedule_type",
    "job_work_from_home", "job_posted_date", "posted_month",
    "job_no_degree_mention", "job_health_insurance",
    "salary_year_avg", "has_skills",
]]

# 7. Save CSVs and SQLite
jobs.to_csv(DATA / "jobs_clean.csv", index=False)
skills.to_csv(DATA / "job_skills_clean.csv", index=False)

with sqlite3.connect(DATA / "india_jobs.db") as conn:
    jobs.to_sql("jobs", conn, if_exists="replace", index=False)
    skills.to_sql("job_skills", conn, if_exists="replace", index=False)

# 8. Summary
print("\nJobs:", jobs.shape, "| Skill rows:", skills.shape)
print("\nRoles:\n", jobs["job_title_short"].value_counts())
print("\nTop cities:\n", jobs["city"].value_counts().head(10))
print("\nTop skills:\n", skills["skill"].value_counts().head(10))
print("\nDate range:", jobs["job_posted_date"].min(), "to", jobs["job_posted_date"].max())