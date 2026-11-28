# India Data Job Market Tracker

An end-to-end analytics project that explores what skills, roles, and cities define the data job market in India, built with Python, SQL (SQLite), and Power BI.

## Questions answered
- Which skills are most in demand for Data Analyst, Data Engineer, Data Scientist, and Business Analyst roles?
- How do skill requirements differ between roles and cities?
- Which roles offer the most remote work?
- Which companies are hiring the most, and when?

## Dataset
Job postings located in India from the public *data_jobs* dataset (2023) by Luke Barousse (https://huggingface.co/datasets/lukebarousse/data_jobs). After cleaning, the project covers **51,080 postings**, of which about **45,800** list at least one skill, and roughly **288,000** job-skill pairs.

## Workflow
1. **Extract** (`get_data.py`): download the dataset and keep only rows where the country is India.
2. **Clean** (`clean_data.py`): remove duplicates, standardize city names (for example Bangalore to Bengaluru), clean job source and company fields, convert posting dates, and split the skills list into a separate one-row-per-skill table. Output: CSV files and an SQLite database.
3. **Analyze** (`run_queries.py`): SQL queries with CTEs and window functions for top skills overall, by role, and by city, remote share by role, monthly postings, and top companies. Results are in `query_output/`.
4. **Visualize**: a three-page Power BI dashboard (`.pbix` and PDF included).

## Key findings
- **Python and SQL lead.** They appear in about 65% of postings that list skills, well ahead of AWS and Spark (about 29%).
- **Roles differ.** Data Scientist postings lean on Python (80%), with R (37%) and TensorFlow (21%). Data Engineer postings lead with SQL (73%) and Python (65%), followed by Spark (41%) and AWS (40%). Data Analyst postings list SQL (66%), Python (45%), Excel (41%), and Tableau (34%).
- **Cities:** Python is the top skill in most major cities, while SQL leads in Hyderabad and Chennai. The gap is widest in Hyderabad (SQL 66% vs Python 56%).
- **Remote work:** Business Analyst (19.0%) and Data Analyst (16.5%) roles are more often remote than Data Engineer (10.6%) and Data Scientist (8.0%) roles.
- **Hiring volume:** Bengaluru has the most postings, followed by Hyderabad and Pune. Postings peaked in January and November 2023.

## Dashboard
![Overview](Images/page1_overview.png.png)
![Skills by role](Images/page2_skills_by_role.png.png)
![Hiring landscape](Images/page3_hiring_landscape.png.png)

## Limitations
- The data covers one year (2023), so it shows a snapshot, not a multi-year trend.
- Counts are job postings, not number of hires, and one job may be posted on several sites.
- About 10% of postings have no skills listed and are excluded from skill percentages.
- Salary is blank on most postings, so salary analysis is not included.
- "Confidential" company names are excluded from the top-companies view.

## Tools
Python (pandas), SQLite, SQL, Power BI

## Author
Charan Chandu Aineru
