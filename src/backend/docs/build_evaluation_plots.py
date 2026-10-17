#!/usr/bin/env python3
"""Build slide-ready plots from the saved model evaluation artifacts."""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/meiporul-matplotlib")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OUT = DOCS / "model_evaluation_plots"
NER_CSV = ROOT / "ner_pipeline/finetune/data/finetune_language_evaluation_20261011_195602.csv"
TOPIC_JSON = ROOT / "models/topic_classifier/experiment_metrics.json"
CLUSTER_JSON = ROOT / "evaluation/results/event_clustering_20261008_223430.json"

BG = "#f7f5ef"
INK = "#172321"
MUTED = "#607068"
GREEN = "#285a46"
TEAL = "#5a9c87"
GOLD = "#c28a28"
BLUE = "#547b9b"
RED = "#a85b50"
GRID = "#dce3dc"


def set_style():
    plt.rcParams.update({
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "axes.edgecolor": "#aebbb2",
        "axes.labelcolor": INK,
        "axes.titlecolor": INK,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.titlesize": 17,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
        "savefig.facecolor": BG,
    })


def finish(fig, filename, note):
    fig.text(0.08, 0.035, note, ha="left", va="bottom", fontsize=9, color=MUTED, wrap=True)
    fig.tight_layout(rect=(0.06, 0.10, 0.98, 0.93))
    fig.savefig(OUT / filename, dpi=200, bbox_inches="tight")
    plt.close(fig)


def read_ner():
    with NER_CSV.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def plot_ner_overall(rows):
    combined = next(row for row in rows if row["language"] == "combined" and row["entity_type"] == "MACRO_AVG")
    metrics = [
        ("Macro precision", float(combined["precision"]), GREEN),
        ("Macro recall", float(combined["recall"]), TEAL),
        ("Macro F1", float(combined["f1_score"]), GOLD),
        ("Micro F1", float(combined["micro_f1"]), BLUE),
        ("Token accuracy", float(combined["token_accuracy"]), RED),
    ]
    fig, ax = plt.subplots(figsize=(11, 5.8))
    xs = np.arange(len(metrics))
    bars = ax.bar(xs, [m[1] for m in metrics], color=[m[2] for m in metrics], width=0.66)
    ax.set_xticks(xs, [m[0] for m in metrics])
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Score")
    ax.set_title("NER validation metrics · combined English and Tamil")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for bar, (_, value, _) in zip(bars, metrics):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.025, f"{value:.4f}", ha="center", va="bottom", fontsize=10, fontweight="bold")
    finish(fig, "ner_overall_metrics.png", "MuRIL fine-tuned model · 7,529 entity spans · validation labels are auto-generated weak labels, not human-verified gold. Event support is zero; token accuracy is secondary.")


def plot_ner_entities(rows):
    labels = ["PERSON", "ORGANIZATION", "LOCATION", "DATE"]
    support_by_lang = {}
    score_by_lang = {}
    for lang in ("en", "ta"):
        subset = {r["entity_type"]: r for r in rows if r["language"] == lang}
        support_by_lang[lang] = [int(float(subset[label]["support"])) for label in labels]
        score_by_lang[lang] = [float(subset[label]["f1_score"]) for label in labels]

    fig, ax = plt.subplots(figsize=(11, 6))
    x = np.arange(len(labels))
    width = 0.34
    en_bars = ax.bar(x - width / 2, score_by_lang["en"], width, color=GREEN, label="English")
    ta_bars = ax.bar(x + width / 2, score_by_lang["ta"], width, color=GOLD, label="Tamil")
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Entity F1")
    ax.set_title("NER entity F1 by language")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=2, loc="upper left")
    for bars, lang in ((en_bars, "en"), (ta_bars, "ta")):
        for i, bar in enumerate(bars):
            score = score_by_lang[lang][i]
            support = support_by_lang[lang][i]
            ax.text(bar.get_x() + bar.get_width() / 2, score + 0.025, f"{score:.3f}\nn={support}", ha="center", va="bottom", fontsize=8)
    finish(fig, "ner_entity_f1_by_language.png", "English and Tamil entity F1 against auto-annotated validation labels. EVENT is omitted because it has zero validation support in both languages. Tamil DATE support is small (n=50).")


def plot_topic(metrics):
    base = metrics["e5_only"]
    fusion = metrics["e5_plus_ner"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.8), gridspec_kw={"width_ratios": [1.1, 1]})
    models = ["E5 + Logistic\nRegression", "E5 + NER +\nLogistic Regression"]
    x = np.arange(2)
    width = 0.31
    cv = [base["cv_macro_f1"], fusion["cv_macro_f1"]]
    held = [base["held_out"]["macro_f1"], fusion["held_out"]["macro_f1"]]
    bars_cv = ax1.bar(x - width / 2, cv, width, color=GREEN, label="Cross-validation macro F1")
    bars_hold = ax1.bar(x + width / 2, held, width, color=GOLD, label="Held-out macro F1")
    ax1.set_xticks(x, models)
    ax1.set_ylim(0, 0.72)
    ax1.set_ylabel("Macro F1")
    ax1.set_title("Candidate model comparison")
    ax1.grid(axis="y", color=GRID, linewidth=0.8)
    ax1.set_axisbelow(True)
    ax1.legend(frameon=False, fontsize=9, loc="upper right")
    for bars in (bars_cv, bars_hold):
        for bar in bars:
            ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.018, f"{bar.get_height():.4f}", ha="center", va="bottom", fontsize=9)

    langs = ["English", "Tamil"]
    lang_x = np.arange(2)
    e5_lang = [base["held_out"]["language_scores"][key]["macro_f1"] for key in ("en", "ta")]
    fusion_lang = [fusion["held_out"]["language_scores"][key]["macro_f1"] for key in ("en", "ta")]
    b1 = ax2.bar(lang_x - width / 2, e5_lang, width, color=GREEN, label="E5 only")
    b2 = ax2.bar(lang_x + width / 2, fusion_lang, width, color=GOLD, label="E5 + NER")
    ax2.set_xticks(lang_x, langs)
    ax2.set_ylim(0, 0.72)
    ax2.set_ylabel("Held-out macro F1")
    ax2.set_title("Held-out results by language")
    ax2.grid(axis="y", color=GRID, linewidth=0.8)
    ax2.set_axisbelow(True)
    ax2.legend(frameon=False, fontsize=9, loc="upper left")
    for bars in (b1, b2):
        for bar in bars:
            ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.018, f"{bar.get_height():.3f}", ha="center", va="bottom", fontsize=9)
    finish(fig, "topic_model_comparison.png", "500 articles (250 per language); 100 held out. Labels are suggested weak labels unless reviewed. E5 + NER CV gain = 0.0011, below the 0.010 selection threshold; its held-out accuracy is 0.46 vs 0.49 for E5 only.")


def plot_clustering(payload):
    results = payload["by_language"]
    langs = ["Tamil", "English"]
    keys = ["ta", "en"]
    metrics = [
        ("Pair accuracy", "accuracy", BLUE),
        ("Same-event precision", "precision", GREEN),
        ("Same-event recall", "recall", RED),
        ("Same-event F1", "f1", GOLD),
        ("Binary macro F1", "macro_f1", TEAL),
    ]
    fig, ax = plt.subplots(figsize=(12, 6.2))
    x = np.arange(len(metrics))
    width = 0.34
    bars_lang = {}
    for i, (lang, color) in enumerate(zip(keys, (GREEN, GOLD))):
        values = [float(results[lang][metric_key]) for _, metric_key, _ in metrics]
        offset = -width / 2 if i == 0 else width / 2
        bars_lang[lang] = ax.bar(x + offset, values, width, color=color, label=langs[i])
    ax.set_xticks(x, [m[0] for m in metrics], rotation=12, ha="right")
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Score")
    ax.set_title("E5 + DBSCAN event clustering · reviewed article pairs")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=2, loc="upper left")
    for lang in keys:
        for bar in bars_lang[lang]:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.025, f"{bar.get_height():.3f}", ha="center", va="bottom", fontsize=8)
    finish(fig, "dbscan_pair_metrics.png", "5,000 balanced same-language pairs: 2,500 each language, with 1,250 same-event pairs per language. Same-event recall is low (Tamil 0.135; English 0.101), so many related pairs are missed.")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    set_style()
    ner_rows = read_ner()
    topic = json.loads(TOPIC_JSON.read_text(encoding="utf-8"))
    cluster = json.loads(CLUSTER_JSON.read_text(encoding="utf-8"))
    plot_ner_overall(ner_rows)
    plot_ner_entities(ner_rows)
    plot_topic(topic)
    plot_clustering(cluster)
    for path in sorted(OUT.glob("*.png")):
        print(path)


if __name__ == "__main__":
    main()
