"""Builds the README charts and tables from the CSVs downloaded from the app.

Put the files in data/ (results*.csv and aws_calls*.csv), then run:
    uv run python analysis.py
Outputs go to charts/ (PNG images and Markdown tables).
"""
import glob
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

os.makedirs("charts", exist_ok=True)


def load(pattern):
    files = glob.glob(pattern)
    if not files:
        raise SystemExit(f"No files match {pattern}")
    return pd.concat([pd.read_csv(f) for f in files], ignore_index=True)


def to_md(df):
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(str(r[c]).replace("|", "/") for c in cols) + " |")
    return "\n".join(lines)


# ------------------------------------------------------------ results
res = load("data/results*.csv").drop_duplicates(["topic", "language"], keep="last")
res = res.sort_values(["topic", "language"])

# Table 1: sentiment by topic and language
t1 = res[["topic", "language", "sentiment", "positive", "negative", "neutral", "mixed"]].round(3)
open("charts/table1_sentiment.md", "w").write(to_md(t1))

# Chart 1: average negative sentiment per edition
avg = res.groupby("language")["negative"].mean()
ax = avg.plot(kind="bar", color=["#4c72b0", "#dd8452", "#55a868"], rot=0)
ax.set_ylabel("Mean negative sentiment score")
ax.set_title("Average negative sentiment per Wikipedia edition")
plt.tight_layout()
plt.savefig("charts/chart1_negative_by_language.png", dpi=150)
plt.close()

# Chart 2: negative sentiment per topic and language
piv = res.pivot(index="topic", columns="language", values="negative")
ax = piv.plot(kind="bar", rot=30, figsize=(9, 5))
ax.set_ylabel("Negative sentiment score")
ax.set_title("Negative sentiment by topic and edition")
plt.tight_layout()
plt.savefig("charts/chart2_negative_by_topic.png", dpi=150)
plt.close()

# Table 2: entities and key phrases
t2 = res[["topic", "language", "entities", "key_phrases"]]
open("charts/table2_entities_phrases.md", "w").write(to_md(t2))

# Table 3: Bedrock framing summaries
t3 = res[["topic", "language", "framing_summary"]]
open("charts/table3_framing.md", "w").write(to_md(t3))

# ------------------------------------------------------------ calls and cost
calls = load("data/aws_calls*.csv").drop_duplicates("request_id", keep="last")
ok = calls[calls.status == "OK"]
summary = ok.groupby("service").agg(
    successful_calls=("request_id", "count"),
    mean_latency_ms=("latency_ms", "mean"),
    est_cost_usd=("est_cost_usd", "sum"),
).round(4).reset_index()
open("charts/table4_calls_costs.md", "w").write(to_md(summary))

print(summary.to_string(index=False))
print(f"\nTotal successful calls: {len(ok)} | total estimated cost: ${ok.est_cost_usd.sum():.4f}")
print("Done: see the charts/ folder.")