# Meiporul Project Report

**A plain-language guide to the system, its results, and next steps**  
**Analysis window:** 1 August to 17 October 2026  
**Prepared:** 21 October 2026  
**Languages:** English and Tamil

## 1 Introduction

Meiporul, also called Veritas Lens in the project files, is a prototype for reading English and Tamil news together. It collects article links from configured RSS feeds, retrieves article text when available, cleans and stores the articles, and adds information such as people and places mentioned, topics, related-event groups, and summaries. A FastAPI service provides stored articles and event groups to a Next.js web reader.

The goal is to help readers find different reports about the same event and return to each publisher's original article. The project can compare English and Tamil text, but its current saved evaluation does not test whether it correctly links an English story to a Tamil story. That ability should be treated as a future research goal until it has been tested on reviewed bilingual examples.

This report describes the code and saved results found in the project on 21 October 2026. For the corpus counts, it keeps articles published on or after 1 August 2026 in `trafiltura_preprocessed.csv`. The filtered file has 6,745 records dated 2 August through 17 October: 3,686 English and 3,059 Tamil. The original export has 6,769 records, so 24 earlier records are left out of these counts. The separate model tests described later may use different data.

### Key points at a glance

- The project connects article collection, text processing, event grouping, topic labels, summaries, an API, and a web reader.
- The filtered export contains 6,745 English and Tamil records from August to mid-October 2026.
- The named-entity model matches its automatically generated labels well, but those labels have not been checked against a human-verified gold set.
- The simpler topic model remains selected. Adding named-entity features did not improve its saved results enough to pass the project's selection rule.
- Event grouping finds only a small share of the reviewed same-event article pairs. This is the clearest measured weakness.
- Summary quality, translation quality, and English-to-Tamil event matching have not been measured in the saved evaluation results.
- Meiporul does not currently score an article's truth, bias, or political leaning and does not rank publishers.

## 2 Literature Review

Research on cross-language event tracking looks at how to find reports in different languages that describe the same real-world event. Rupnik and colleagues studied this problem in multilingual news streams [1]. Their work supports organizing news around events while keeping links to the original articles. It also shows why English-to-Tamil matching needs its own test: using a multilingual model by itself does not prove that the matches are correct.

Meiporul uses multilingual E5 to turn articles into number vectors that represent meaning. Texts with related meanings should have vectors that are closer together [2]. This is a practical way to compare English and Tamil text without translating every article first. However, broad benchmark results cannot tell us whether it works well on local news. The project needs a reviewed test set of article pairs.

The project uses DBSCAN to group articles that are close in meaning [3]. DBSCAN does not require the number of event groups to be chosen in advance, and it can leave unrelated articles out of a group. One risk is that a chain of similar articles can join two stories whose ends are not very similar. Meiporul adds time and named-entity checks and then refines groups. The saved evaluation still needs to show whether these safeguards help.

MuRIL was developed with a focus on Indian languages and translated or transliterated text [4]. Meiporul uses a fine-tuned MuRIL model for named-entity recognition when a local model checkpoint is available. It also has a multilingual WikiNeural fallback. A fair comparison would run both models on the same human-reviewed English and Tamil examples.

For summaries, the project uses the multilingual mT5 and XL-Sum model family when available [5, 6]. These resources make it possible to generate summaries in multiple languages. A model can still leave out important context, add unsupported details, or perform differently by language. The project's language checks and extractive fallback help the software run; they do not prove the summaries are accurate or useful.

ROUGE and chrF compare a generated summary with a human-written reference summary [7]. Meiporul has code for these measures, but it does not have completed reference summaries or saved scores. Weak supervision can help create training labels more quickly [8], but labels made automatically may also carry the assumptions or mistakes of the rules that created them.

Research on news bias describes several different things that can affect coverage: which events or sources are selected, which views are left out, word choice, story placement, and framing [9]. Work on factuality and political bias also shows that these are separate prediction tasks [10]. A left–center–right scale developed for one political setting may not fit Tamil Nadu's multi-party context. For Meiporul, a locally designed set of clear labels is a better starting point than giving each publisher one broad political label.

## 3 Research Gaps

**English-to-Tamil event matching has not been tested.** The saved event test contains English pairs and Tamil pairs, but not a dedicated set of English–Tamil pairs about the same events. The project therefore cannot report cross-language matching accuracy.

**Event grouping misses many related pairs.** It finds only 13.52% of the reviewed same-event Tamil pairs and 10.08% of the English pairs. The settings for similarity, dates, named entities, and cluster refinement need further study.

**Some test labels are uncertain.** The named-entity results use automatically generated labels, not labels independently checked by people. The project does not record whether all topic labels were human-reviewed. Scores should be read as agreement with the saved labels, not as confirmed real-world accuracy.

**Some classes and language samples are small or missing.** The named-entity test has no EVENT examples, so EVENT performance is unknown. Tamil DATE has only 50 examples. The topic test has just 50 held-out examples per language, which makes detailed comparisons uncertain.

**Summary quality has not been measured.** The reference-summary file is an empty template. No ROUGE or chrF results were saved for generated or extractive summaries.

**There is no validated bias measure for this project.** Meiporul has no agreed bilingual guide for labeling news framing and no reviewed dataset for measuring publisher-level patterns. Framing, source diversity, factual support, and political endorsement are different ideas; one score should not stand in for all of them. The system currently has no bias score or publisher ranking.

**The August cutoff is not yet a saved pipeline setting.** This report applies an August 2026 publication-date filter to the corpus counts. In the checked project, historical reprocessing uses the calendar year 2026 and live ingestion uses a separate freshness rule. Future runs should save the date cutoff with their metadata and apply it consistently.

## 4 Contributions

The project's contributions are in connecting the parts of a bilingual news system and recording early evaluation results. It does not introduce a new general-purpose language model or clustering algorithm.

- **One connected workflow:** RSS discovery, article extraction, cleaning, storage, named-entity recognition, embeddings, event grouping, topic assignment, summaries, API delivery, and a browser reader are part of one research application.
- **Articles remain traceable:** Article text and model outputs stay linked to source information. PostgreSQL is the live database; CSV exports support review and annotation.
- **Event grouping uses several checks:** The system combines meaning similarity with date and named-entity checks. It refines clusters to reduce chains of weak matches and can leave isolated articles ungrouped.
- **Saved comparisons are available:** The project has result files for named entities, topic models, and reviewed event pairs, including language breakdowns.
- **Limits are reported with the scores:** The report separates automatic labels, labels with unknown review status, human-reviewed article pairs, and tasks with no saved evaluation.

## 5 Architecture / Proposed Work

The diagram shows the project's main modules. The “scheduler and queue” label comes from an earlier architecture description. Current execution should be understood from the active collection and processing scripts described below.

[[FIGURE: images/meiporul_pipeline_overview.png | Figure 1. Main parts of Meiporul. The scheduler-and-queue label is historical; current processing is driven by the checked scripts.]]

### How an article moves through the system

1. **Find articles:** Read configured RSS feeds and check for new links, duplicates, and freshness.
2. **Retrieve and clean text:** Extract article text from the publisher's page when possible. Use the feed text as a fallback, then clean and standardize the record.
3. **Save the article:** Store the article and source details in PostgreSQL. CSV files are also used for inspection and annotation.
4. **Add language information:** Use fine-tuned MuRIL for named entities when a local checkpoint is available; otherwise, use the multilingual WikiNeural fallback. This stage looks for people, organizations, places, dates, and event mentions.
5. **Represent article meaning:** Use `intfloat/multilingual-e5-base` to create vectors for English and Tamil articles. Headlines receive extra weight, and long article text is split into chunks.
6. **Group related reports:** Apply DBSCAN to vector similarity, with date and typed-entity checks. A complete-link step refines clusters to limit weak chain merges.
7. **Add topics and summaries:** The selected topic candidate uses E5 embeddings with Logistic Regression. When available, summaries use the source-language mT5/XL-Sum path. If generation is unavailable or fails checks, the system can use source sentences.
8. **Show results:** Save enriched records, then serve stored article and event information through FastAPI to the Next.js reader.

Batch processing writes results for later reading, so the web reader usually does not need to run large language models for every page view. PostgreSQL remains the live record store; CSV is an export for analysis and review.

### Proposed work for coverage and framing

A future coverage study should first create a labeling guide with people who understand Tamil journalism and the local political context. The guide could separately record which sources are quoted, whether headlines match the article body, how the story is framed, and whether relevant perspectives are covered. Each label should point to evidence in the article and allow reviewers to mark uncertainty. Publisher-level summaries should wait until there are enough reviewed stories across topics and dates, and should show sample counts and uncertainty. Political party preference should not be used as a shortcut label for bias. Factual accuracy should be studied separately.

## 6 Justification of Architecture Choice

**RSS and publisher-page extraction** work together: RSS helps discover new articles, and page extraction can recover text missing from a feed. Keeping feed text as a fallback makes collection less dependent on one method. Publishers change their page layouts, so extraction quality still needs monitoring.

**PostgreSQL** keeps articles, source information, and model outputs together. It supports repeatable reads through the API and lets the project update model results without losing the original article record. CSV exports make manual review easier. To reproduce future runs cleanly, the project should also save the code and model versions used.

**Multilingual E5** gives the system one way to compare English and Tamil text without translating every article. Giving headlines extra weight may help identify the main event, while splitting long articles helps limit the effect of very long text. These are reasons for the design, not proof that E5 is the best option for this collection. A reviewed retrieval test is still needed.

**DBSCAN with date and entity checks** can form a changing number of event groups and leave unrelated articles out. Date limits can block implausible matches across distant periods, and named entities can support a similarity match. The current low recall suggests that the rules may be too strict or the similarity settings need adjustment.

**MuRIL for named entities** is a sensible model family to evaluate for Indian-language text, with WikiNeural as a fallback. The saved results do not yet prove that MuRIL is better. Both systems should be compared on the same human-reviewed examples.

**E5 with Logistic Regression for topics** is smaller and easier to inspect than the feature-fusion alternative. The project required the E5-plus-NER model to improve cross-validation macro F1 by at least 0.010. Its gain was only 0.0011, so it did not pass the selection rule. The small test set and unknown label-review status limit how strongly this result can be generalized.

**mT5 summaries with an extractive fallback** give the project a generated-summary option and a source-sentence fallback. This helps the software continue when generation is unavailable or fails checks. It does not show which summary method is better. Human-written references and a factuality review are needed.

**Separate API and reader layers** keep heavy text processing away from ordinary page views. The reader can show saved article and event results, while processing scripts can be run separately. This design also makes it easier for researchers to inspect stored outputs.

## 7 Baselines Comparisons

A baseline is a comparison point. “Not measured” means the project has no saved, comparable test result for that item; it does not mean the score is zero.

| Task | What was compared | What the saved results show |
|---|---|---|
| Named entities | Fine-tuned MuRIL and WikiNeural fallback | MuRIL macro span F1 is 0.8815 against automatic labels. There is no matching fallback score, so the models cannot be ranked fairly. |
| Topics | E5 + Logistic Regression and E5 + NER + Logistic Regression | E5 + NER improved cross-validation macro F1 by 0.0011, below the 0.010 rule. E5-only also scored higher on the held-out set, so it remains selected. |
| Event grouping | E5 + DBSCAN and a simple balanced-pair reference | Accuracy was 0.5400 for Tamil and 0.5424 for English. A simple one-class prediction would score 0.50 on this balanced set. Event recall is low. |
| Summaries | Generated and extractive methods | No reference summaries or ROUGE/chrF results are saved. The methods cannot be ranked. |
| Embeddings | E5 and alternatives in benchmark code | No comparable retrieval results are saved. No model advantage is established. |
| Translation | Optional NLLB helper and possible alternatives | No reviewed translation test set or translation score is saved. Quality is unknown. |

The 0.50 event reference is only a sanity check: it comes from predicting one class for every pair in a set that is half same-event and half different-event. It is not a competing clustering system. A fair model comparison should use the same reviewed pairs, date window, and sampling method.

## 8 Results

### 8.1 Corpus profile

The August-onward filter leaves 6,745 records dated 2 August to 17 October 2026. October is only counted through the 17th. The uneven monthly totals mean this is not a balanced sample of news coverage over time.

| Publication period | English | Tamil | Total |
|---|---:|---:|---:|
| August | 80 | 132 | 212 |
| September | 1,181 | 1,067 | 2,248 |
| October through 17 October | 2,425 | 1,860 | 4,285 |
| **Total** | **3,686** | **3,059** | **6,745** |

The filtered export has 6,632 non-empty summaries, 3,737 articles assigned to event clusters across 1,207 cluster IDs, and 113 articles without an assigned topic. These are counts from the export, not measures of quality. The topic labels are distributed as follows:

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

### 8.2 Named-entity recognition

Named-entity recognition (NER) finds items such as people, organizations, places, and dates in article text. In the latest saved run, MuRIL's overall macro span F1 is **0.8815** across 7,529 entity examples. Its macro precision is 0.8534, macro recall is 0.9123, micro F1 is 0.8607, and token accuracy is 0.9672.

In plain terms, F1 combines precision and recall into one score. Precision asks how often a predicted entity is correct. Recall asks how many of the available labeled entities the model finds. The scores here compare MuRIL with automatically generated labels, not with a human-verified gold set. The EVENT class has no test examples, so its performance is unknown. Token accuracy is less useful because most words are not named entities.

[[FIGURE: images/ner_overall_metrics.png | Figure 2. Overall named-entity results for English and Tamil. The labels were generated automatically, and EVENT had no test examples.]]

English macro F1 is 0.9215; Tamil macro F1 is 0.8175. The 0.1040 difference shows that the combined score hides a language gap. By entity type, combined F1 is 0.8578 for PERSON, 0.8135 for ORGANIZATION, 0.8773 for LOCATION, and 0.9775 for DATE. Tamil DATE has only 50 examples, compared with 104 English DATE examples. EVENT is omitted from the figure because it has no examples in either language.

[[FIGURE: images/ner_entity_f1_by_language.png | Figure 3. Named-entity F1 by language. EVENT is omitted because it had no test examples; Tamil DATE has a small sample.]]

### 8.3 Topic classification

The saved topic experiment contains 500 examples across 11 topics: 250 English and 250 Tamil. It holds out 100 examples for testing, with 50 in each language.

E5 plus Logistic Regression scored 0.5623 macro F1 in five-fold cross-validation, 0.4806 macro F1 on the held-out set, and 0.49 held-out accuracy. Adding named-entity features produced 0.5634 cross-validation macro F1, 0.4496 held-out macro F1, and 0.46 held-out accuracy. The cross-validation improvement was only 0.0011, below the required 0.010, so the E5-only model remains selected.

On the held-out set, English F1 was 0.3962 for E5-only and 0.3372 for E5 plus NER. Tamil F1 was 0.5519 for both. The project does not record whether these topic labels were all reviewed by people.

[[FIGURE: images/topic_model_comparison.png | Figure 4. Topic-model results across cross-validation, held-out testing, and language slices. Review status for topic labels is unknown.]]

### 8.4 Event grouping

The latest test checks 5,000 reviewed article pairs from the same language: 2,500 Tamil and 2,500 English. For each language, 1,250 pairs describe the same event and 1,250 describe different events. It does not test English–Tamil pairs.

| Language | Pair accuracy | Same-event precision | Same-event recall | Same-event F1 | Binary macro F1 | Reviewed pairs |
|---|---:|---:|---:|---:|---:|---:|
| Tamil | 0.5400 | 0.7101 | 0.1352 | 0.2272 | 0.4499 | 2,500 |
| English | 0.5424 | 0.8630 | 0.1008 | 0.1805 | 0.4315 | 2,500 |

Here, precision is the share of predicted same-event pairs that really belong together. Recall is the share of all reviewed same-event pairs that the system finds. The system is often right when it links two articles, but it misses many related pairs: it finds about 14% of Tamil and 10% of English same-event pairs. This low recall can leave coverage of one event split across multiple event pages.

[[FIGURE: images/dbscan_pair_metrics.png | Figure 5. Event-pair results for Tamil and English. The system has high precision but finds only a small share of same-event pairs.]]

### 8.5 Summary, embedding, and translation results

The project has no human-written reference summaries and no saved ROUGE or chrF scores. Summary quality has not been measured. The code includes embedding benchmarks, but there are no saved comparable results for alternative models. An optional NLLB translation path exists, but there is no reviewed parallel test set or translation score. Quality for these parts is unknown.

## 9 Discussion on Results

The results describe different kinds of evidence and should not be combined into one overall quality score. Named-entity recognition was checked against automatic labels. Topic labels have an unknown review status. Event grouping was checked against human-reviewed article pairs. These differences matter when interpreting the numbers.

The named-entity score of 0.8815 shows that MuRIL agrees with the project's automatic labeling process. It does not prove the model agrees with independent human judgment. The 0.1040 English–Tamil F1 gap also shows why results should be reported separately by language. A stronger test would use bilingual human-checked labels, include every entity class, and compare MuRIL with WikiNeural on the same examples.

For topic classification, E5-only follows the project's selection rule and did better on the held-out sample. But the test has only 100 held-out examples across 11 topics, and the label review status is unknown. A larger test with human-reviewed and event-separated examples is needed before making a strong claim about reliability.

Event grouping is the clearest problem in the saved results. Its precision is relatively high, but recall is very low. This means the system usually has a reason when it links a pair, yet it leaves most related pairs unlinked. Future tuning should improve recall while tracking precision and cluster quality on the same fixed test set. These scores do not show how well English and Tamil reports are matched to each other.

The corpus is uneven across months: 212 records in August, 2,248 in September, and 4,285 through 17 October. This may reflect how long collection ran, which feeds were available, or how processing worked, as well as changes in news volume. The date cutoff was applied for this report; it is not yet applied as a consistently saved setting in every operational pipeline path. Future runs should store the cutoff, code version, model versions, processing failures, and record counts.

Bias and coverage should be studied separately from factual accuracy. A first study could ask which sources are quoted, whether relevant viewpoints appear, how headlines frame the story, and whether evaluative language is used. Reviewers should define these labels in English and Tamil, point to evidence in each article, record uncertainty, and resolve disagreements. Any publisher-level summary should show how many reviewed articles support it and how uncertain it is. A model output should not be presented as a fact about political allegiance.

## 10 Conclusions

Meiporul is a working prototype that collects English and Tamil news, processes article text, groups possible event coverage, assigns topics, generates summaries, and serves results in a web reader. The report's August-onward filter covers 6,745 records published from 2 August through 17 October 2026.

The saved results are mixed. MuRIL agrees well with automatic named-entity labels, with lower scores for Tamil and no EVENT examples in the test. E5-only remains the selected topic model because adding NER features did not meet the project's improvement rule. Event grouping finds only about 10–14% of reviewed same-event pairs. There are no saved quality results for summaries, translation, alternative embeddings, or English-to-Tamil event matching.

The next steps are to save the date filter as part of each reproducible run, create bilingual tests checked by people, and improve event-grouping recall while monitoring precision. A future study of bias or news coverage should start with clear local definitions and article evidence. Reports should say exactly what was tested and where the evidence is uncertain.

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
