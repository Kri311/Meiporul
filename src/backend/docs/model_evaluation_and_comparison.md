# Model evaluation and comparison

**Project:** Meiporul / Veritas Lens bilingual news pipeline  
**Evidence checked:** saved artifacts in this checkout as of 16 October 2026  
**Reading rule:** a metric is reported only when a saved result file contains it. “Not measured” means the repository has an implementation or model path, but no comparable saved evaluation result. It does not mean a score of zero.

For a concise, slide-ready score table, metric analysis, and plots, see
[`evaluation_results_for_slides.md`](evaluation_results_for_slides.md).

## At a glance

| Feature | Current path / model | Saved evaluation | Comparison outcome |
|---|---|---|---|
| Named entity recognition | Fine-tuned `google/muril-base-cased`; Babelscape WikiNeural fallback | Latest MuRIL run: macro span F1 **0.8815**, token accuracy **0.9672**, against automatically generated labels | Tamil macro F1 **0.8175**; English **0.9215**. Scores are teacher/rule agreement, not human-gold accuracy. No comparable numerical WikiNeural fallback score is saved. |
| Topic classification | `intfloat/multilingual-e5-base` embeddings + Logistic Regression | 500 bilingual rows; 100 held out; suggested-topic labels may be weak | E5-only selected by the configured CV gate. E5+NER scored a slightly higher CV macro F1 (+0.0011) but lower held-out macro F1 and accuracy. |
| Event grouping | E5 vectors + DBSCAN, dates and NER corroboration | 5,000 human-labeled same-language pairs, 2,500 per language | Latest pairwise macro F1: Tamil **0.4499**, English **0.4315**. Same-event recall is low; many gold-positive pairs are missed. |
| Article/event summaries | `csebuetnlp/mT5_multilingual_XLSum`; extractive sentence fallback | No human-reference results saved; reference CSV is still just its header | ROUGE-1/2/L F1 and chrF are implemented, but neither abstractive nor extractive output currently has a scored comparison. |
| Embeddings | Active: `intfloat/multilingual-e5-base`; benchmark experiment: Tamil-ai model | No saved embedding benchmark result found | No measured model ranking. Current benchmark registry only contains Tamil-ai/tamil-embed-base, despite its module docstring describing three candidates. |
| Translation | Optional `facebook/nllb-200-distilled-600M` helper | No saved translation evaluation | BLEU/chrF/COMET or a reviewed bilingual test set is not present in the project evaluation artifacts. |

## 1. Named entity recognition

### Latest saved fine-tuning run

The latest result is `20261011_203544` (it duplicates the `20261011_195547` scores under a later run timestamp), using `google/muril-base-cased` token classification. The evaluator reports exact BIO-span entity metrics as well as token accuracy.

| Evaluation slice | Precision | Recall | Macro F1 | Micro F1 | Token accuracy | Entity support |
|---|---:|---:|---:|---:|---:|---:|
| Combined English + Tamil | 0.8534 | 0.9123 | **0.8815** | 0.8607 | 0.9672 | 7,529 |
| Tamil | 0.7728 | 0.8696 | **0.8175** | 0.7970 | 0.9536 | 3,059 |
| English | 0.9040 | 0.9401 | **0.9215** | 0.9057 | 0.9780 | 4,470 |

Combined per-entity F1 is PERSON **0.8578** (n=2,211), ORGANIZATION **0.8135** (n=1,482), LOCATION **0.8773** (n=3,682), and DATE **0.9775** (n=154). EVENT has **zero support** in this validation file, so it has no meaningful measured score. English is stronger than Tamil in this saved run, especially for ORGANIZATION (English 0.8420; Tamil 0.7341).

**Critical limitation:** `validation_basis` says “auto-generated weak labels; not human-reviewed ground truth.” These values measure agreement with automatic annotation labels. Token accuracy can also look high when non-entity tokens dominate. Treat exact-span precision/recall/F1 as the more informative figures, and do not present these values as verified real-world accuracy.

### Historical run comparison

| Run | Macro precision | Macro recall | Macro F1 | Token accuracy | Evidence caveat |
|---|---:|---:|---:|---:|---|
| 2026-09-17 | 0.6085 | 0.5886 | 0.5956 | 0.9443 | Label source and split details are not recorded in the summary. |
| 2026-10-08 | 0.9351 | 0.9629 | 0.9485 | 0.9993 | Provenance is not recorded in the summary; not a confirmed apples-to-apples comparison. |
| 2026-10-11 (latest detailed run) | 0.8534 | 0.9123 | 0.8815 | 0.9672 | Explicitly evaluated against auto-generated weak labels. |

The large swings and incomplete provenance mean these historical values should not be interpreted as a controlled improvement/regression series. The 10-11 detailed result is the only one with an explicit validation-basis note.

### Fallback and experimental NER paths

- **Babelscape/WikiNeural fallback:** the repository includes a sample-output report, but it contains examples and latency only, not gold entity spans or P/R/F1. A defensible fallback score is **not available**.
- **Rule-based cleanup/date/entity recovery:** deterministic post-processing has no independent labeled evaluation artifact.
- **Human-gold NER evaluation:** not saved. The evaluator supports exact-span P/R, micro/macro F1, per-entity support, token accuracy, and language-separated results; a reviewed BIO test set is needed.

## 2. Topic classification

`experiment_metrics.json` records 500 bilingual examples (250 Tamil, 250 English), 11 topics, and a 100-row held-out split (50 per language). Its label source is the `topic` column, documented as suggested weak labels unless manually reviewed. No file records whether all 500 labels have since been reviewed, so the results below remain weak-label estimates.

### E5-only vs E5 + NER

| Candidate | 5-fold CV macro F1 | Held-out macro F1 | Held-out accuracy | English macro F1 / accuracy (n=50) | Tamil macro F1 / accuracy (n=50) |
|---|---:|---:|---:|---:|---:|
| E5 + Logistic Regression | 0.5623 | **0.4806** | **0.49** | 0.3962 / 0.42 | 0.5519 / 0.56 |
| E5 + NER features + Logistic Regression | **0.5634** | 0.4496 | 0.46 | 0.3372 / 0.36 | 0.5519 / 0.56 |

The configured selection rule requires E5+NER to exceed E5-only CV macro F1 by at least **0.010**. Its observed gain was only **0.0011**, so the selected/deployed candidate remains E5-only. The fused candidate also scored lower on this held-out set (macro F1 −0.0310; accuracy −0.03). The held-out set was marked “for reporting” by the experiment code, not for model selection.

### MuRIL and runtime fallbacks

- **Fine-tuned MuRIL topic classifier:** a `muril_finetuned` artifact exists, but `experiment_metrics.json` and `selected.json` contain no MuRIL score row. Comparable CV/held-out metrics are therefore **not saved**. Do not infer its quality from the existence of its model files.
- **Multilingual zero-shot fallback** (`MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli`): implementation and confidence/margin thresholds exist; no saved per-language classification report or held-out score exists.
- **Bilingual keyword fallback / headline override:** implementation exists; no independent labeled evaluation is saved. The suggestion labels in the training CSV are seeded from the same keyword rules, so evaluating the rule fallback against those suggestions would be circular and misleading.
- **Current evaluation metrics:** macro F1 drives candidate selection; held-out macro F1, accuracy, per-class precision/recall/F1, and per-language macro F1/accuracy are reported. The saved experiment has no confidence interval or repeated-seed variance.

## 3. Event clustering

The evaluator compares the current `cluster_id` assignments pairwise against the reviewed `event_pairs.csv`. The latest saved result (`event_clustering_20261008_223430`) contains 5,000 same-language pairs with balanced labels: 2,500 Tamil and 2,500 English, each with 1,250 same-event pairs. No pairs were skipped.

| Language | Pair accuracy | Same-event precision | Same-event recall | Same-event F1 | Binary macro F1 | Pair count |
|---|---:|---:|---:|---:|---:|---:|
| Tamil | 0.5400 | 0.7101 | 0.1352 | 0.2272 | **0.4499** | 2,500 |
| English | 0.5424 | 0.8630 | 0.1008 | 0.1805 | **0.4315** | 2,500 |

The main weakness is **same-event recall**: the current clustering catches only 13.52% of Tamil and 10.08% of English gold-positive pairs in this evaluation. High precision on positive predictions does not offset the large number of missed matches. Accuracy is near the 50% baseline on this deliberately balanced pair set.

Earlier saved runs used smaller pair sets (100 pairs/language, then 500 pairs/language). They are not directly comparable because the evaluation set expanded and cluster assignments can change. Compare threshold or clustering changes only on the same frozen reviewed pairs and report both languages separately.

## 4. Summarization

The live abstractive path uses `csebuetnlp/mT5_multilingual_XLSum` when available; a local LoRA adapter can be configured. If generation fails, is weakly grounded, or returns the wrong language, the pipeline uses source sentences as an extractive fallback. Event-card previews are also extractive for speed.

The project has **no saved summary quality score**. `src/backend/evaluation/annotations/summaries.csv` has only its header, and no summary-evaluation result files or saved LoRA training metadata were found. Consequently:

- Neither base mT5 nor a fine-tuned adapter has a measured held-out score in this checkout.
- The extractive fallback has no measured score either.
- ROUGE-1/2/L F1 and character n-gram chrF are implemented for Tamil and English, but require human reference summaries. A shared reference set is needed to compare the abstractive and extractive paths fairly.
- Training code records validation loss, but validation loss alone would not establish factuality, coverage, or summary usefulness.

## 5. Embeddings, retrieval, and translation experiments

The production clustering/semantic path uses `intfloat/multilingual-e5-base` embeddings. The older embedding benchmark code describes Tamil-ai, E5, and BGE-M3 candidates, but its current `MODELS` registry contains only `Tamil-ai/tamil-embed-base`; no saved metric output was found. Do not claim a completed three-model benchmark or a measured embedding winner.

The benchmark scripts define similarity distributions, cross-language nearest-neighbor similarity/precision-at-k, and encoding throughput. Those diagnostics are useful but do not by themselves prove event retrieval quality; the reviewed pairwise clustering results above are the available end-task evidence.

`facebook/nllb-200-distilled-600M` appears in an optional translation helper. No reviewed parallel corpus, translation metric output, or human adequacy evaluation is saved, so translation quality is **not measured**.

## 6. Feature-level evaluation coverage

| Feature / fallback | Current evidence | Metrics available or implemented | Status |
|---|---|---|---|
| Fine-tuned MuRIL NER | Saved latest run, weak labels | Exact-span P/R/F1, micro/macro F1, token accuracy, language/entity breakdown | Measured on weak labels; human-gold evaluation needed |
| Babelscape NER fallback | Qualitative example report | No gold-based metric artifact | Not measured |
| E5 topic classifier | Saved 500-row experiment | CV/held-out macro F1, accuracy, per-language and per-class reports | Measured on labels whose review state is unknown |
| E5 + NER topic experiment | Saved comparison | Same as above; CV selection gate | Measured on same weak/uncertain labels; not selected |
| MuRIL topic classifier | Model artifact only | Evaluation code supports CV/holdout reports | No saved comparable scores |
| Zero-shot / rule topic fallbacks | Runtime implementations | Macro F1, accuracy and per-language reports can be computed on reviewed labels | Not measured; keyword-generated suggestions are a circular target |
| E5 + DBSCAN event grouping | Three saved snapshots; latest uses 5,000 reviewed pairs | Pair accuracy, P/R/F1, macro F1, same-event support, language breakdown | Measured; weak positive recall |
| mT5 and extractive summary fallback | No reference annotations/results | ROUGE-1/2/L F1, chrF, per-language means | Not measured; annotation template is empty |
| Embedding model alternatives | Benchmark source code only | Similarity/retrieval diagnostics and throughput | No saved model comparison |
| NLLB translation helper | Runtime module only | No project metric runner/result | Not measured |
| UI ranking, card filtering, sanitization, ingestion quality checks | Deterministic application features | No offline labeled quality benchmark found | Functional behavior, not model quality, is not numerically evaluated here |

## 7. Evaluation plan to close the gaps

1. Create a reviewed, event-disjoint bilingual topic test set and record label reviewer, date, language, and class support. Score E5, E5+NER, MuRIL, zero-shot, and the rules on the **same** frozen split; include macro F1, accuracy, per-class P/R/F1, per-language scores, and confusion matrices.
2. Create a reviewed BIO NER test set with non-empty examples for every entity type and both languages. Score MuRIL and WikiNeural on the exact same texts/spans. Report exact-span micro/macro F1 and entity support; keep token accuracy secondary.
3. Keep the existing reviewed clustering pairs frozen; for each DBSCAN/threshold experiment, save the configuration and pairwise results. Prioritize same-event recall and macro F1 alongside precision.
4. Add reviewed human reference summaries for English and Tamil, grouped so related articles/events cannot cross the train/validation boundary. Score mT5, LoRA (if trained), and extractive fallback on identical held-out event groups with ROUGE-1/2/L F1 and chrF; add a small human factuality/coverage review because overlap metrics do not verify factual correctness.
5. For embedding alternatives and NLLB translation, first define reviewed retrieval pairs or parallel translations. Save model revision, data split, language support, runtime, metrics, and environment with each result.

## Reproducibility pointers

- NER scores: `src/backend/ner_pipeline/finetune/data/ner_finetuning_results_20261011_203544.csv`, `ner_finetuning_results_latest.csv`, and matching `finetune_summary_*.csv` / `finetune_language_evaluation_*.csv`.
- Topic scores: `src/backend/models/topic_classifier/experiment_metrics.json` and `selected.json`.
- Clustering scores: `src/backend/evaluation/results/event_clustering_20261008_223430.json` and `.csv`.
- Evaluation methods and annotation instructions: `src/backend/evaluation/README.md`.
- Summary reference template: `src/backend/evaluation/annotations/summaries.csv`.
