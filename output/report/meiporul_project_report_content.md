# Meiporul Bilingual News Analysis Project

**Research report on the system architecture, evaluation results, and research direction**  
**Analysis window:** 1 August to 17 October 2026  
**Prepared:** 21 October 2026  
**Languages:** English and Tamil

## 1 Introduction

Meiporul, also known in the repository as Veritas Lens, is a bilingual news analysis prototype for English and Tamil reporting. It gathers articles from configured RSS feeds, retrieves fuller article text where available, cleans and stores the records, and enriches them with named entities, semantic embeddings, event clusters, topic labels, and article summaries. A FastAPI service exposes stored article and event data to a Next.js reader.

The project addresses a practical discovery problem. Reports about the same event can be spread across multiple publishers and languages, making it difficult for a reader to find related coverage and compare the source articles. The system aims to organize articles around events and provide a path back to each publisher's original reporting. English–Tamil event matching and coverage comparison are important intended capabilities, but they must be demonstrated on a reviewed cross-language test set before they can be described as measured performance.

This report summarizes the code and saved experimental evidence available in the repository as of 21 October 2026. For the corpus profile, it applies a publication-date filter of 1 August 2026 or later to `trafiltura_preprocessed.csv`. That produces 6,745 records dated 2 August through 17 October 2026: 3,686 English and 3,059 Tamil records. The source export contains 6,769 records in total; 24 records before August 2026 are excluded from this report's corpus counts. The model evaluation sets described later are separate saved artifacts and should not be assumed to use this same date-filtered corpus.

The report makes three distinctions throughout. First, current software functions are separated from proposed capabilities. Second, measured results are distinguished from features with no saved evaluation. Third, automatic or uncertain labels are not treated as equivalent to independently reviewed ground truth. In particular, Meiporul does not currently determine whether an article is true, false, politically aligned, or biased. Source-orientation metadata, where present, is not a model verdict about an individual article or publisher.

The central finding is that the repository contains a functioning article-to-event reading pipeline and reproducible evaluation artifacts for named entity recognition, topic classification, and same-language event clustering. The model results are mixed: NER agrees well with automatically generated labels, the selected topic model has modest held-out performance, and event clustering misses many same-event pairs. Summary quality, embedding alternatives, translation quality, and cross-language event linking remain unmeasured.

## 2 Literature Review

Cross-lingual event tracking seeks to connect documents in different languages that describe the same real-world event. Rupnik et al. studied cross-language document similarity and event tracking in multilingual news streams, supporting the event-centered approach of grouping related reports while preserving access to source documents [1]. Their work also reinforces an important evaluation point: cross-language linking is a distinct task. The existence of multilingual representations alone does not establish that Tamil and English reports have been matched correctly.

The project uses multilingual E5 embeddings to represent article text in a shared vector space. The multilingual E5 technical report describes contrastively trained text embeddings intended for multilingual retrieval and semantic similarity [2]. Such embeddings provide a practical basis for comparing text across languages, but their general benchmark performance does not guarantee reliable matching on local news, named entities, or time-sensitive events. Corpus-specific pair evaluation is still needed.

DBSCAN is a density-based clustering method that discovers dense groups without requiring a fixed number of clusters and can leave isolated records as noise [3]. Those properties fit a news stream whose event count changes over time. Density-connected clusters can also link documents through long chains even when the endpoints are dissimilar. Meiporul therefore supplements clustering with publication-time and entity-overlap safeguards and applies a complete-link refinement to split groups when their members fail pairwise constraints. Those safeguards are implementation choices; their benefit must be tested on fixed reviewed data.

For Indian-language NLP, MuRIL was pretrained with a focus on Indian languages and translated or transliterated text [4]. The project uses a fine-tuned MuRIL model for named entity recognition when a local checkpoint is available and retains a multilingual WikiNeural fallback. MuRIL is a reasonable starting point for Tamil and English entity extraction, but model selection should be based on the same human-reviewed examples for both systems.

The summarization path uses the multilingual mT5/XLSum family when available [5, 6]. mT5 treats text generation as a text-to-text task, and XL-Sum provides multilingual news-summary training data. These resources make multilingual summarization feasible, but pretrained models can omit context, introduce unsupported details, or produce uneven language quality. The project's source-language checks and extractive fallback are operational safeguards, not evidence of summary quality.

ROUGE compares generated summaries with reference summaries using lexical overlap measures, including n-grams and longest common subsequences [7]. Meiporul's evaluation code supports ROUGE-1, ROUGE-2, ROUGE-L F1, and character n-gram chrF. Such metrics become usable only after the project has human-written reference summaries, and they do not on their own assess factual support or usefulness. Weak supervision can reduce annotation effort, as described by Ratner et al. [8], but automatically generated labels inherit the assumptions and errors of their labeling functions.

Research on media bias warns against treating “bias” as one simple score. Hamborg, Donnay, and Gipp review forms such as event and source selection, omission, word choice, story placement, and framing, and argue for connecting computational methods with established social-science concepts [9]. Nakov et al. survey media factuality and political-bias prediction, including the common left–center–right setup in Western political contexts [10]. These formulations are not automatically transferable to Tamil Nadu's multi-party setting. For this project, a locally grounded, explicitly defined annotation scheme is a more defensible future direction than assigning a publisher a party label or a single unqualified bias rank.

## 3 Research Gaps

**Cross-language event evaluation.** The latest saved event-clustering evaluation contains reviewed English-only and Tamil-only article pairs. It does not include a dedicated Tamil–English same-event test set. The implementation may compare multilingual vectors, but the project cannot report cross-language linking accuracy from the current evidence.

**Low event recall.** On the balanced reviewed pair set, same-event recall is 0.1352 for Tamil and 0.1008 for English. Many related article pairs are not placed together. Thresholds, date windows, entity overlap, and cluster refinement need to be examined on one frozen evaluation set.

**Weak or uncertain model labels.** The latest NER score is calculated against automatically generated labels, not a human-verified gold set. The topic experiment includes 500 examples, but the repository does not record whether all labels were reviewed. These scores should be read as agreement with the available labels, not as confirmed real-world accuracy.

**Missing classes and small language slices.** The NER evaluation has no EVENT examples, so performance for that entity type is not measured. Tamil DATE support is small. Topic evaluation has only 50 held-out examples per language, limiting confidence in fine-grained comparisons.

**No summary quality results.** The summary annotation CSV is only a template and contains no human reference rows. There are no saved ROUGE or chrF results for the abstractive path or extractive fallback. Summary generation is implemented but remains unevaluated.

**No validated bias framework for this corpus.** The project does not have an agreed definition, bilingual annotation codebook, or reviewed Tamil-English dataset for news framing or publisher-level tendencies. A binary or left–center–right political axis would import an assumption that may not fit a multiparty political environment. Article framing, source diversity, factual support, and political endorsement are different constructs and should not be collapsed into one label. There is no current bias score or outlet ranking in the system.

**Reproducible date scope.** The August-onward filter is applied to this report's corpus analysis. In the checked repository, historical reprocessing utilities use calendar-year 2026 selection and live ingestion has a separate freshness rule; the August cutoff is not yet a consistently persisted operational pipeline parameter. A reproducible production slice should store the cutoff with run metadata and apply it consistently in exports and downstream evaluation.

## 4 Contributions

The project's contributions are implementation and evaluation contributions rather than a new general-purpose NLP algorithm.

1. **Integrated bilingual workflow.** The repository connects RSS discovery, publisher-page extraction, cleaning, persistence, entity recognition, embeddings, clustering, topic assignment, summary generation, API delivery, and a browser reader in one local research application.
2. **Traceable source records.** Article and derived fields remain tied to source metadata and article records. PostgreSQL is the live persistence layer, while CSV exports support inspection, reporting, and annotation.
3. **Hybrid event grouping.** The event path combines multilingual E5 similarity with date constraints and typed-entity overlap, then applies a complete-link refinement to control transitive merges and leaves isolated articles unclustered where appropriate.
4. **Comparative evaluation artifacts.** The repository contains saved NER, topic-model, and event-pair results with language-level breakdowns. These artifacts make it possible to describe both measured performance and evidence limitations.
5. **Explicit uncertainty reporting.** The report distinguishes weak-label NER, topic labels with unknown review status, human-reviewed same-language event pairs, and unmeasured summary and translation paths rather than presenting them as interchangeable scores.

## 5 Architecture / Proposed Work

The high-level project diagram below summarizes the intended modules. Its scheduler-and-queue block reflects a historical architecture description; the active workflow should be understood from the current scripts and services described in this section.

[[FIGURE: images/meiporul_pipeline_overview.png | Figure 1. Repository architecture overview. The scheduler-and-queue label is historical; current execution is driven by the checked ingestion and processing scripts.]]

The current processing path is: configured RSS sources → fetch and extract → clean and normalize → persist canonical article records → run entity recognition and embeddings → group candidate events → assign topics and generate article summaries → persist enriched outputs and exports → serve stored article and event data through FastAPI → present it in the Next.js reader.

| Stage | Current implementation | Purpose |
|---|---|---|
| Acquisition | Configured RSS feeds, URL normalization, freshness and duplicate checks, publisher-page extraction with Trafilatura and RSS fallback | Discover stories and retrieve article text while retaining source identity |
| Cleaning and persistence | Shared text cleaning; PostgreSQL as the live source of truth; CSV export for inspection | Normalize text and keep article metadata and processing outputs traceable |
| Entity recognition | Fine-tuned MuRIL when an available local checkpoint is configured; multilingual WikiNeural fallback | Extract people, organizations, locations, dates, and event mentions |
| Semantic representation | `intfloat/multilingual-e5-base`; headline-weighted article representations with body chunking | Create vectors for semantic comparison across Tamil and English |
| Event grouping | DBSCAN over cosine distance with publication-time and typed-entity safeguards; complete-link cluster refinement | Identify candidate related articles while limiting chain merges |
| Topic assignment | E5 embeddings plus Logistic Regression as the selected supervised candidate; fallback paths exist | Assign a bilingual editorial taxonomy to articles |
| Summaries | Source-language mT5/XLSum path when available; source-sentence extraction when generation fails or does not pass checks | Provide concise article and event summaries for reading |
| Delivery | FastAPI endpoints and a Next.js reader | Serve persisted results without running large models on every page request |

The stages are designed to be rerun independently where possible. Batch enrichment writes outputs for later use, while the API primarily serves stored records. The canonical CSV is useful for analysis and annotation but does not replace the live database as the system of record.

**Proposed research extension for coverage and framing.** A future media-analysis layer should begin with an annotation scheme designed with Tamil journalism and political-context expertise. It should separate article-level dimensions such as source diversity, attribution, headline–body alignment, framing or word choice, and coverage of relevant perspectives. Each label should include an evidence span, an uncertainty or abstain option, and provenance. Publisher-level summaries should be calculated only after enough articles have been reviewed across topics and time periods; they should include sample counts and uncertainty rather than a single unsupported rank. Political party preference should not serve as a proxy label for bias, and factuality should remain a separate research task.

## 6 Justification of Architecture Choice

**RSS plus publisher-page extraction** gives the project a practical discovery layer across configured sources. RSS is efficient for finding new items, while page extraction can recover article text that is missing or abbreviated in a feed. Keeping the feed content as a fallback reduces dependence on any one extraction path. The trade-off is uneven source coverage and publisher markup changes, which require source-level monitoring and provenance.

**PostgreSQL persistence** suits the need to store source records together with article text and derived model outputs. It supports repeatable API reads and makes it possible to update enrichment without discarding article identity. CSV exports lower the barrier to manual inspection and annotation. Database schemas and local artifacts still need versioned run metadata for clean reproduction.

**Multilingual E5 embeddings** provide a common representation for English and Tamil semantic similarity without first translating every article. Headline weighting emphasizes event identity, and body chunking reduces the influence of very long articles. The reason for choosing E5 is the bilingual retrieval use case, not a demonstrated win on this corpus; a reviewed retrieval benchmark is still needed.

**DBSCAN with temporal and entity constraints** avoids choosing the number of events in advance and allows unrelated articles to remain noise. Date limits reduce implausible links across distant time periods. Typed entities can corroborate a semantic match, while complete-link refinement limits some density-chain merges. The measured low recall indicates that the current safeguards or thresholds may be too conservative.

**MuRIL for NER** is a reasonable model family to evaluate for Indian-language text. A fallback model helps the pipeline run when a local fine-tuned checkpoint is unavailable. A controlled comparison on the same bilingual human-labeled spans is required before claiming the preferred model is better.

**E5 plus Logistic Regression for topics** is comparatively compact and interpretable against a more complex feature-fusion candidate. The saved selection rule required the E5+NER candidate to improve cross-validation macro F1 by at least 0.010. Its observed gain was 0.0011, so the additional feature path was not selected. The held-out result also favors E5-only, although the dataset is small and label review is uncertain.

**mT5 summaries with extractive fallback** provide a generative path while retaining a source-sentence option when the model is unavailable, produces the wrong language, or fails grounding checks. This is a graceful runtime design, but it does not establish that either summary type is accurate or useful. A shared human reference set and factuality review are needed.

**Separate API and reader layers** keep large-model processing out of ordinary article-page requests. Persisted event and article outputs support responsive browsing and keep the reader closer to the recorded processing result. This separation fits a local research prototype whose models and data need ongoing inspection.

## 7 Baselines Comparisons

The comparison table below includes only candidates with saved results or a clearly defined reference. “Not measured” means that no comparable evaluation artifact was found; it is not a zero score.

| Task | Current candidate | Baseline or alternative | Saved comparison | Interpretation |
|---|---|---|---|---|
| NER | Fine-tuned MuRIL | Multilingual WikiNeural fallback | MuRIL macro span F1 0.8815 against weak labels; no comparable fallback precision, recall, or F1 | No controlled model ranking is available |
| Topic classification | E5 + Logistic Regression | E5 + NER + Logistic Regression | CV macro F1 0.5623 vs 0.5634; held-out macro F1 0.4806 vs 0.4496; accuracy 0.49 vs 0.46 | Fusion's 0.0011 CV gain is below the 0.010 selection gate; E5-only remains selected |
| Event grouping | E5 + DBSCAN with guards | Balanced uninformative pair reference | Accuracy 0.5400 Tamil / 0.5424 English; positive recall 0.1352 / 0.1008; balanced reference accuracy 0.50 | Accuracy is only modestly above the reference and recall is weak |
| Summarization | mT5/XLSum with extractive fallback | Each other on identical reviewed examples | No reference rows or saved ROUGE/chrF results | No quality ranking is available |
| Embeddings | Multilingual E5 | Alternatives in benchmark code | No saved comparable retrieval result | No measured ranking or retrieval advantage |
| Translation | Optional NLLB helper | Human translation or another model | No parallel evaluation data or metric output | Translation quality is not measured |

The clustering reference is intentionally limited: on a balanced set of 50% positive and 50% negative pairs, predicting one class for every pair gives 0.50 accuracy. It is a sanity check, not a strong competing clustering algorithm. A valid algorithm comparison should use the same reviewed pair set, publication window, and pair sampling method.

## 8 Results

### 8.1 Corpus profile

The filtered export contains 6,745 records dated 2 August through 17 October 2026. October is a partial month and includes records through 17 October. The distribution is concentrated in September and October; monthly volume should not be interpreted as a balanced time sample.

| Month in 2026 | English | Tamil | Total |
|---|---:|---:|---:|
| August | 80 | 132 | 212 |
| September | 1,181 | 1,067 | 2,248 |
| October through 17 October | 2,425 | 1,860 | 4,285 |
| **Total** | **3,686** | **3,059** | **6,745** |

The filtered rows include 6,632 non-empty summaries, 3,737 records with a cluster assignment across 1,207 distinct cluster IDs, and 113 unassigned topic rows. These counts describe the export snapshot, not an independent quality evaluation. Topic labels are distributed as follows:

| Topic label | Article rows |
|---|---:|
| Other current affairs | 1,930 |
| Crime and justice | 905 |
| World affairs | 640 |
| Public services and incidents | 596 |
| India governance | 587 |
| Tamil Nadu governance | 523 |
| Sports | 450 |
| Business and economy | 298 |
| Education and employment | 261 |
| Health, science, and environment | 247 |
| Technology and telecom | 195 |
| Unassigned | 113 |

### 8.2 Named entity recognition

The latest saved MuRIL validation run reports combined macro precision 0.8534, macro recall 0.9123, macro span F1 0.8815, micro F1 0.8607, and token accuracy 0.9672 over 7,529 entity instances. English macro F1 is 0.9215 and Tamil macro F1 is 0.8175, a 0.1040 gap. These scores are measured against automatically generated weak labels, not human-verified gold annotations. EVENT has no validation support; its performance is not evaluated. Token accuracy is secondary because non-entity tokens are numerous.

[[FIGURE: images/ner_overall_metrics.png | Figure 2. Combined English and Tamil NER validation metrics. Labels are automatically generated weak labels; EVENT has zero support and token accuracy is secondary.]]

For entity types with support, DATE has the highest combined F1 at 0.9775; PERSON is 0.8578, LOCATION is 0.8773, and ORGANIZATION is 0.8135. The language plot shows lower Tamil F1 for PERSON, ORGANIZATION, LOCATION, and DATE in this validation run. Tamil DATE support is small (n=50), while English DATE support is 104. EVENT is omitted from the language plot because it has zero support in both languages.

[[FIGURE: images/ner_entity_f1_by_language.png | Figure 3. NER entity F1 by language in the saved validation run. EVENT is omitted because its validation support is zero.]]

### 8.3 Topic classification

The saved bilingual experiment contains 500 examples (250 per language) across 11 topics, with 100 examples held out (50 per language). E5 plus Logistic Regression achieved a 5-fold cross-validation macro F1 of 0.5623, held-out macro F1 of 0.4806, and held-out accuracy of 0.49. E5 plus NER achieved CV macro F1 of 0.5634, held-out macro F1 of 0.4496, and accuracy of 0.46. The E5+NER CV gain is 0.0011, below the 0.010 selection threshold; therefore E5-only remains selected. The held-out English F1 is 0.3962 for E5-only and 0.3372 for E5+NER. Tamil held-out F1 is 0.5519 for both. Review status for the underlying topic labels is not recorded.

[[FIGURE: images/topic_model_comparison.png | Figure 4. Saved topic candidate comparison across cross-validation, held-out performance, and language slices. Topic-label review status is unknown.]]

### 8.4 Event clustering

The latest evaluation uses 5,000 reviewed same-language article pairs: 2,500 Tamil and 2,500 English pairs, with 1,250 same-event and 1,250 different-event pairs in each language. Tamil pair accuracy is 0.5400, same-event precision 0.7101, recall 0.1352, same-event F1 0.2272, and binary macro F1 0.4499. English pair accuracy is 0.5424, same-event precision 0.8630, recall 0.1008, same-event F1 0.1805, and binary macro F1 0.4315.

| Language | Pair accuracy | Same-event precision | Same-event recall | Same-event F1 | Binary macro F1 | Reviewed pairs |
|---|---:|---:|---:|---:|---:|---:|
| Tamil | 0.5400 | 0.7101 | 0.1352 | 0.2272 | 0.4499 | 2,500 |
| English | 0.5424 | 0.8630 | 0.1008 | 0.1805 | 0.4315 | 2,500 |

[[FIGURE: images/dbscan_pair_metrics.png | Figure 5. E5 and DBSCAN pair metrics on the latest 5,000-pair reviewed evaluation. Same-event recall is low in both languages.]]

### 8.5 Summary, embedding, and translation evaluation status

The repository contains no human reference summary rows and no saved ROUGE or chrF outputs. The evaluation script supports ROUGE-1, ROUGE-2, ROUGE-L F1, and chrF, but the reference file is an empty template. Summary quality is therefore not measured. Embedding benchmark code exists, but no saved alternative-model result supports a ranking. An optional NLLB translation path exists, but there is no reviewed parallel set or translation score.

## 9 Discussion on Results

The project demonstrates integration and measurable experimentation, but it does not yet establish a single overall quality score. Each task has a different evaluation basis: NER uses automatically generated labels; topic labels have unknown review status; and clustering uses human-reviewed same-language pairs. These results should remain separate and be described with their sample sizes and label provenance.

NER's combined 0.8815 macro span F1 is useful evidence that the fine-tuned model agrees with its automatic annotation pipeline. It is not an estimate against independent human judgment. The 0.1040 English–Tamil F1 gap indicates that the combined result hides a meaningful language difference. A reviewed bilingual gold set should include adequate support for every entity class, especially EVENT and Tamil DATE, and should compare MuRIL with the fallback on identical articles.

Topic results support keeping the simpler E5-only model under the project's saved selection rule. Adding NER features did not meet the required CV improvement and reduced the held-out macro F1 and accuracy. However, 100 held-out examples are too few for a stable claim across 11 classes, especially with only 50 examples per language and uncertain label review. A larger event-disjoint, human-reviewed dataset is needed before drawing a deployment-quality conclusion.

Event clustering is the clearest measured weakness. High positive precision, particularly for English, coexists with very low recall. The present thresholds identify only about 10–14% of reviewed same-event pairs. In the application, that can fragment related coverage across separate event pages. Tuning should therefore focus on recall and macro F1 while tracking precision and cluster purity on the same frozen pair set. The current result says nothing direct about Tamil–English cross-language matching.

The corpus window is also uneven. August contains 212 rows, compared with 2,248 in September and 4,285 through 17 October. Differences across these months can reflect feed coverage, collection duration, or processing status, not only news volume. The 6,745-row filter was applied for this report; operational reprocessing and live freshness rules are not identical to a persistent August cutoff. Future results should record the filter, code revision, model revisions, processing failures, and counts in run metadata.

Bias analysis should proceed as a separate, carefully scoped study. The current system does not produce an outlet ranking. Rather than map Tamil Nadu publishers to a left–center–right scale or infer party support, the project can first ask narrower and observable questions: which sources are quoted, which relevant perspectives appear in the event cluster, how headlines frame the article body, and whether evaluative wording is used. Human annotators should define and label those dimensions in Tamil and English, record evidence spans and uncertainty, and adjudicate disagreements. Model evaluation should report per-dimension precision, recall, F1, macro scores, language breakdowns, and inter-annotator agreement. Publisher-level summaries should be aggregated over enough reviewed articles across topics and time, with uncertainty and counts shown. This would support comparative coverage research without presenting a model's political inference as fact.

Before claims about factuality or bias can be made, the project also needs explicit target definitions. Factual accuracy asks whether claims are supported by reliable evidence; framing asks how an event is selected and presented; political alignment asks about a relationship to political actors or positions. These constructs may be related, but they are not interchangeable. A transparent annotation scheme and review process are prerequisites to any trained classifier.

## 10 Conclusions

Meiporul is an integrated bilingual news aggregation and event-reading prototype with RSS collection, article extraction and cleaning, source-linked persistence, NER, multilingual embeddings, event clustering, topic assignment, summaries, an API, and a web reader. Applying the report's 1 August 2026 cutoff yields 6,745 source-export records dated 2 August through 17 October 2026.

The saved evaluation evidence is mixed. MuRIL has high agreement with automatically generated NER labels, with a notable English–Tamil gap. E5-only topic classification remains selected because adding NER features did not pass the configured improvement gate and performed worse on the held-out sample. Event clustering has very low same-event recall on reviewed same-language pairs. Summary quality, alternative embeddings, translation, and cross-language event linking have no saved evaluation results.

The next research step is to make the date-scoped corpus reproducible, build human-reviewed bilingual evaluation sets, and prioritize clustering recall without losing precision. Any bias or coverage-analysis extension should start from a locally grounded, multi-dimensional codebook and human-reviewed evidence. The project should report what it measures and the uncertainty around it, without turning source metadata or model output into an unsupported verdict about truth, bias, or political allegiance.

## 11 References

[1] Rupnik, J., Muhič, A., Leban, G., Fortuna, B., and Grobelnik, M. (2017). News Across Languages—Cross-Lingual Document Similarity and Event Tracking (Extended Abstract). *Proceedings of IJCAI*, 5050–5054. https://www.ijcai.org/proceedings/2017/720

[2] Wang, L., Yang, N., Huang, X., Yang, L., Majumder, R., and Wei, F. (2024). Multilingual E5 Text Embeddings: A Technical Report. arXiv:2402.05672. https://arxiv.org/abs/2402.05672

[3] Ester, M., Kriegel, H.-P., Sander, J., and Xu, X. (1996). A Density-Based Algorithm for Discovering Clusters in Large Spatial Databases with Noise. *Proceedings of KDD*, 226–231. https://cdn.aaai.org/KDD/1996/KDD96-037.pdf

[4] Khanuja, S. et al. (2021). MuRIL: Multilingual Representations for Indian Languages. arXiv:2103.10730. https://arxiv.org/abs/2103.10730

[5] Xue, L. et al. (2021). mT5: A Massively Multilingual Pre-trained Text-to-Text Transformer. *Proceedings of NAACL-HLT*, 483–498. https://aclanthology.org/2021.naacl-main.41/

[6] Hasan, T. et al. (2021). XL-Sum: Large-Scale Multilingual Abstractive Summarization for 44 Languages. *Findings of ACL-IJCNLP*, 4693–4703. https://aclanthology.org/2021.findings-acl.413/

[7] Lin, C.-Y. (2004). ROUGE: A Package for Automatic Evaluation of Summaries. *Text Summarization Branches Out*, 74–81. https://aclanthology.org/W04-1013/

[8] Ratner, A., Bach, S. H., Ehrenberg, H., Fries, J., Wu, S., and Ré, C. (2017). Snorkel: Rapid Training Data Creation with Weak Supervision. *Proceedings of the VLDB Endowment*, 11(3), 269–282. https://www.vldb.org/pvldb/vol11/p269-ratner.pdf

[9] Hamborg, F., Donnay, K., and Gipp, B. (2019). Automated Identification of Media Bias in News Articles: An Interdisciplinary Literature Review. *International Journal on Digital Libraries*, 20, 391–415. https://doi.org/10.1007/s00799-018-0261-y

[10] Nakov, P., An, J., Kwak, H., Manzoor, M. A., Mujahid, Z. M., and Sencar, H. T. (2024). A Survey on Predicting the Factuality and the Bias of News Media. *Findings of ACL 2024*, 15947–15962. https://aclanthology.org/2024.findings-acl.944/
