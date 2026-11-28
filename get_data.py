from datasets import load_dataset

ds = load_dataset("lukebarousse/data_jobs", split="train")
df = ds.to_pandas()

india = df[df["job_country"] == "India"]
india.to_csv(r"D:\India_Job_Market_Analysis\Data\india_jobs.csv", index=False)

print(india.shape)
print(india.columns.tolist())
print(india[["job_title_short", "job_title", "job_location", "job_skills"]].head(5))
print(india.isna().sum())