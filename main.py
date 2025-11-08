# Create a reproducible plotting pipeline + data template for the user's SLR figures.
# We'll:
# 1) Build a CSV template (studies.csv) pre-filled with S1..S10 + placeholder rows for S11..S30.
# 2) Generate 3 charts from the CSV:
#    (a) Publication year trend.
#    (b) Task distribution (transcription, tagging/annotation, OCR correction, georeferencing, linked data, other).
#    (c) QC method distribution (redundancy, expert review, guidelines/training, gamification/reputation, AI validation, other).
# 3) Save each chart as PNG and SVG, IEEE-friendly (single-plot, default matplotlib colors, no seaborn).
#
# The user can later edit the CSV (e.g., add 2024–2025 studies) and re-run the same code block to refresh the figures.

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# 1) Read/create CSV template
csv_path = Path("studies_template.csv")
if not csv_path.exists():
    # Create template with S1..S10 + placeholders for S11..S30
    data = {
        "Study_ID": [f"S{i}" for i in range(1, 31)],
        "Year": [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024] + [""] * 20,
        "Tasks": [
            "transcription; image_annotation",
            "ocr_correction",
            "georeferencing; tagging_linked_data",
            "transcription",
            "image_annotation; other_policy_ethics",
            "ocr_correction; georeferencing",
            "tagging_linked_data",
            "transcription; image_annotation",
            "other_quality_framework",
            "georeferencing"
        ] + [""] * 20,
        "QC_Methods": [
            "redundancy",
            "expert_review",
            "guidelines_training",
            "gamification_reputation",
            "ai_validation",
            "other",
            "redundancy",
            "expert_review",
            "guidelines_training",
            "gamification_reputation",
            "ai_validation",
            "other",
        ] + [""] * 20
    }
    df = pd.DataFrame(data)
    df.to_csv(csv_path, index=False)
# Load the CSV
df = pd.read_csv(csv_path)

# Helper functions to compute counts
def split_and_count(series):
    counts = {}
    for cell in series.dropna().astype(str):
        parts = [p.strip() for p in cell.split(";") if p.strip()]
        for p in parts:
            counts[p] = counts.get(p, 0) + 1
    return pd.Series(counts).sort_values(ascending=False)

# Clean data for plotting (ignore empty/placeholder rows)
df_plot = df[df["Year"].astype(str).str.len() > 0].copy()
df_plot["Year"] = pd.to_numeric(df_plot["Year"], errors="coerce")
df_plot = df_plot.dropna(subset=["Year"])

# 2a) Publication year trend
year_counts = df_plot.groupby("Year").size().sort_index()

plt.figure(figsize=(6,4), dpi=200)
year_counts.plot(kind="bar")
plt.xlabel("Publication year")
plt.ylabel("Number of studies")
plt.title("Publication year trend (studies per year)")
plt.tight_layout()
pub_png = "fig_publication_trend.png"
pub_svg = "fig_publication_trend.svg"
plt.savefig(pub_png, bbox_inches="tight")
plt.savefig(pub_svg, bbox_inches="tight")
plt.close()

# 2b) Task distribution
task_counts = split_and_count(df_plot["Tasks"])
# Map friendly labels
label_map_tasks = {
    "transcription": "Transcription",
    "image_annotation": "Image annotation/tagging",
    "ocr_correction": "OCR correction",
    "georeferencing": "Georeferencing",
    "tagging_linked_data": "Linked data/semantic tagging",
    "other_policy_ethics": "Other (policy/ethics)",
    "other_quality_framework": "Other (quality framework)",
    "other_platform": "Other (platform/politics)",
    "linking_context": "Linking context",
    "other_engagement_analysis": "Other (engagement/analysis)",
    "other_sustainability_modeling": "Other (sustainability/modeling)",
    "storytelling": "Storytelling"
}
task_counts.index = [label_map_tasks.get(k, k) for k in task_counts.index]

plt.figure(figsize=(6,4), dpi=200)
task_counts.plot(kind="bar")
plt.xlabel("Task type")
plt.ylabel("Count of studies")
plt.title("Distribution of crowdsourced curation tasks")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
task_png = "fig_task_distribution.png"
task_svg = "fig_task_distribution.svg"
plt.savefig(task_png, bbox_inches="tight")
plt.savefig(task_svg, bbox_inches="tight")
plt.close()

# 2c) QC method distribution
qc_counts = split_and_count(df_plot["QC_Methods"])
label_map_qc = {
    "redundancy": "Redundancy/consensus",
    "expert_review": "Expert review",
    "guidelines_training": "Guidelines/training",
    "gamification_reputation": "Gamification/reputation",
    "ai_validation": "AI-assisted validation",
    "other": "Other"
}
qc_counts.index = [label_map_qc.get(k, k) for k in qc_counts.index]

plt.figure(figsize=(6,4), dpi=200)
qc_counts.plot(kind="bar")
plt.xlabel("QC method")
plt.ylabel("Count of studies")
plt.title("Dominant quality-control methods")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
qc_png = "fig_qc_distribution.png"
qc_svg = "fig_qc_distribution.svg"
plt.savefig(qc_png, bbox_inches="tight")
plt.savefig(qc_svg, bbox_inches="tight")
plt.close()

(pub_png, pub_svg, task_png, task_svg, qc_png, qc_svg, str(csv_path))
