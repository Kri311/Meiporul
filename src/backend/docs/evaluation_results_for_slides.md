# Evaluation results and analysis for slides

**Artifact basis:** latest saved NER and topic experiments, and the latest saved event-clustering evaluation in this checkout.  
**Interpretation:** NER metrics are against weak automatic labels; topic label review status is not recorded; clustering uses reviewed human-labeled pairs. Keep those evidence differences visible when presenting results.

## Slide 1 · NER evaluation

### Metric table

| Slice | Precision | Recall | Macro F1 | Micro F1 | Token accuracy | Support |
|---|---:|---:|---:|---:|---:|---:|
| Combined English + Tamil | 0.8534 | 0.9123 | **0.8815** | 0.8607 | 0.9672 | 7,529 |
| English | 0.9040 | 0.9401 | **0.9215** | 0.9057 | 0.9780 | 4,470 |
| Tamil | 0.7728 | 0.8696 | **0.8175** | 0.7970 | 0.9536 | 3,059 |

| Entity · combined | F1 | Support |
|---|---:|---:|
| PERSON | 0.8578 | 2,211 |
| ORGANIZATION | 0.8135 | 1,482 |
| LOCATION | 0.8773 | 3,682 |
| DATE | 0.9775 | 154 |
| EVENT | Not evaluated | 0 |

### Slide analysis

MuRIL shows **0.8815 macro F1** against the generated validation labels, with English higher than Tamil by **0.1040 F1**. DATE is strongest among entity types with support, while ORGANIZATION is the weakest supported entity type overall. EVENT has zero validation support, so it must be called “not evaluated,” not scored as a failure. Token accuracy is high but secondary because non-entity tokens are common. These scores indicate agreement with automatic annotations, not verified entity accuracy.

![NER overall validation metrics](/home/owl/text_analytics/project/veritas_lens_alt/src/backend/docs/model_evaluation_plots/ner_overall_metrics.png)

![NER entity F1 by language](/home/owl/text_analytics/project/veritas_lens_alt/src/backend/docs/model_evaluation_plots/ner_entity_f1_by_language.png)

## Slide 2 · Topic classification comparison

### Metric table

| Candidate | Cross-validation macro F1 | Held-out macro F1 | Held-out accuracyNER EvaluationNER EvaluationNER EvaluationNER EvaluationNER EvaluationNER EvaluationNER Evaluation | English held-out macro F1 | Tamil held-out macro F1 |
|---|---:|---:|---:|---:|---:|
| E5 + Logistic Regression | 0.5623 | **0.4806** | **0.49** | 0.3962 | 0.5519 |
| E5 + NER + Logistic Regression | **0.5634** | 0.4496 | 0.46 | 0.3372 | 0.5519 |

The E5 + NER cross-validation gain is **0.0011**, below the required **0.010** selection threshold. It also falls behind E5-only on held-out macro F1 by **0.0310** and on accuracy by **0.03**. E5-only therefore remains selected. Both candidates have limited held-out performance, especially for English; add manually reviewed bilingual examples before treating these as real-world accuracy estimates. The 500 labels may be weak rule suggestions; review status is not recorded.

![Topic model comparison across cross-validation, held-out, and language slices](/home/owl/text_analytics/project/veritas_lens_alt/src/backend/docs/model_evaluation_plots/topic_model_comparison.png)

## Slide 3 · Event clustering evaluation

### Metric table

| Language | Pair accuracy | Same-event precision | Same-event recall | Same-event F1 | Binary macro F1 | Pairs |
|---|---:|---:|---:|---:|---:|---:|
| Tamil | 0.5400 | 0.7101 | 0.1352 | 0.2272 | **0.4499** | 2,500 |
| English | 0.5424 | 0.8630 | 0.1008 | 0.1805 | **0.4315** | 2,500 |

The pair set is balanced with 1,250 same-event and 1,250 different-event pairs per language, so accuracy is interpretable but sits near chance. Positive precision is high, especially for English, but positive recall is very low: clustering identifies only **13.5%** of Tamil and **10.1%** of English same-event pairs. Focus tuning on same-event recall and macro F1, and compare changes on this same frozen reviewed pair set.

![Event clustering pair metrics](/home/owl/text_analytics/project/veritas_lens_alt/src/backend/docs/model_evaluation_plots/dbscan_pair_metrics.png)

## Slide 4 · Summarization evaluation status

The evaluation code supports per-language ROUGE-1, ROUGE-2, ROUGE-L F1, and chrF against human reference summaries. The saved reference file contains only its header, so there are **no summary scores to plot yet**. Do not use zero-height bars: they would imply a measured failure instead of missing evaluation data. Add reviewed Tamil and English reference summaries and compare mT5 generation with extractive fallback on the same held-out event groups.

## Suggested closing takeaway

The project has measurable evaluation coverage for NER, topic classification, and event clustering, but the evidence is not equally strong: NER and topic scores depend on weak or uncertain labels, while clustering has reviewed pair labels and exposes a clear recall gap. Summary quality remains unmeasured until human references are added.

## Rebuilding the plots

Run `python src/backend/docs/build_evaluation_plots.py` from the repository root. The script reads the saved score artifacts and writes the four PNGs under `src/backend/docs/model_evaluation_plots/`.
