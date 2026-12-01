# Veritas Lens: Bilingual News Event Analysis Project Report

## Introduction

Veritas Lens, also called Meiporul ("Eye of Truth"), is a bilingual news analysis project for English and Tamil reporting. It collects articles from configured RSS feeds, extracts and cleans publisher pages, preserves article and source provenance, and enriches each article with named entities, semantic representations, a topic label, and a source-language bullet summary. Related articles are grouped into event pages and served through a FastAPI backend and Next.js interface.

The project is motivated by a practical problem: readers encounter coverage of the same event across publishers and languages, but the reporting is scattered across feeds and pages. An event-centered view can make it easier to find related coverage and inspect the original sources. The broader product direction includes comparison of coverage across publishers. Source orientation metadata, where configured, is a source-level annotation; it is not a model judgment that an article is true, false, or biased. The current implementation should therefore be described as an ingestion, enrichment, event-grouping, and summarization system. It does not yet establish validated claims about outlet bias, factuality, or coverage blind spots.

This report describes the implementation and saved evaluation evidence in the repository as of 16 October 2026. It distinguishes implemented functions from proposed extensions and reports missing evaluation as unmeasured rather than assigning it a score.

## Literature Review

Cross-lingual event tracking aims to connect reports in different languages that describe the same real-world event. Rupnik et al. describe cross-language document similarity and linking article clusters across languages in a multilingual news stream [1]. Their work supports the event-centric framing used here: the system should identify related coverage while allowing readers to return to the underlying documents. It also highlights that cross-lingual similarity is a distinct task that must be evaluated, rather than assumed from the use of a multilingual model.

Multilingual sentence embeddings provide a common representation for semantic similarity, retrieval, and clustering. The E5 family is trained using weakly supervised contrastive learning, and the multilingual E5 report documents models intended for multilingual text representation [2]. Veritas Lens uses multilingual E5 embeddings to represent headline-weighted article text. Embeddings allow Tamil and English text to be compared in one vector space, but a model's general multilingual benchmark results do not establish its accuracy on Tamil-English news event matching.

DBSCAN is a density-based clustering method that can identify dense groups while leaving isolated observations as noise, without requiring the number of clusters in advance [3]. These properties suit a changing stream of news articles, where the number and size of active events vary. However, DBSCAN's density-connected clusters can include long transitive chains. The project therefore refines candidate clusters using complete-link checks and time constraints to reduce merges when some article pairs are too distant.

For Indian-language NLP, MuRIL was pretrained with an emphasis on Indian languages and translated or transliterated text [4]. It is used by the project as the fine-tuned NER path, with a multilingual WikiNeural model available as a fallback. Its pretraining focus motivates its selection for Tamil-English entity extraction, but application-specific quality still requires a reviewed test set.

For generation, mT5 uses a text-to-text approach and was pretrained on Common Crawl data covering 101 languages [5]. Veritas Lens uses the multilingual XLSum checkpoint for article summarization when available. Multilingual pretraining provides a practical starting point, but does not by itself guarantee factual, complete, or appropriately phrased summaries for Tamil news. The project's source-language checks and extractive fallback are operational safeguards; both paths still need direct human evaluation.

ROUGE compares generated summaries with human reference summaries using overlap measures such as n-grams and longest common subsequences [6]. The project implements ROUGE-1, ROUGE-2, and ROUGE-L F1, as well as chrF, for summary evaluation. Such automatic scores can support repeatable comparisons, but reference-based overlap does not alone establish factuality or usefulness. Weak supervision can reduce the cost of preparing training labels, as described by Ratner et al. [7], but outputs from automatic labelers remain noisy and are not equivalent to independently reviewed ground truth.

## Research Gaps

The project addresses an integration problem, but several research and evaluation gaps remain.

First, Tamil-English event grouping has not been validated on a dedicated cross-language same-event test set. The saved clustering evaluation contains same-language article pairs. Cross-lingual embeddings make cross-language clustering possible in the implementation, but that capability should not be reported as measured cross-language accuracy.

Second, the saved clustering result has very low same-event recall. Many manually labeled positive pairs are not assigned to the same cluster. The current thresholds and safeguards need calibration on a representative, fixed test set before event groups can be treated as dependable.

Third, NER and topic results have limited label quality. The latest NER validation uses automatically generated weak labels, and the review status of topic labels is not recorded. These results measure agreement with uncertain labels, not confirmed performance against independent human annotation.

Fourth, there is no scored English-Tamil summary reference set in the repository. The project cannot yet compare the abstractive summarizer against its extractive fallback or make a measured claim about summary quality.

Fifth, the project's intended comparison of coverage and source orientation is not yet supported by a validated methodology or evaluation. Outlet-level orientation buckets in configuration should be treated as provisional project metadata with documented provenance. An article-level bias score, factuality judgment, or claim that a story is a blind spot would need a clearly defined construct, review process, and evidence beyond the current pipeline.

Finally, the repository does not contain a completed embedding-model benchmark or comparable scores for several implemented fallbacks, including zero-shot NER and topic classification. This limits conclusions about whether the selected models outperform reasonable alternatives on this corpus.

## Contributions

The project's contributions are engineering and evaluation contributions, not a claim of a new general-purpose NLP algorithm.

1. It integrates RSS ingestion, publisher-page extraction, bilingual cleaning, article provenance, semantic enrichment, topic assignment, summary persistence, event grouping, API delivery, and a web interface in one local-first application.
2. It stores article and derived information so that summaries, entities, topics, and event assignments can be traced back to their source articles. PostgreSQL acts as the live source of truth, with a canonical CSV export for inspection and annotation.
3. It combines multilingual E5 similarity with publication-date constraints and bounded entity-overlap evidence for candidate event clusters, then applies complete-link refinement to reduce transitive over-merging.
4. It provides bilingual NER and topic-model training/evaluation paths, source-language summary persistence, and a source-sentence fallback when generation is unavailable or insufficiently grounded.
5. It records comparative evidence and its limitations. The current scorecard distinguishes weak-label results, reviewed clustering pairs, missing summary scores, and unmeasured model alternatives instead of presenting them as equivalent evidence.

## Proposed Work and Architecture

The current end-to-end data path is:

RSS feeds → article extraction and cleaning → PostgreSQL persistence → NER and embeddings → event clustering → topic assignment → article summaries → event-summary merge and exports → FastAPI → Next.js interface.

The feed fetcher reads configured RSS sources, canonicalizes article URLs, checks for duplicates and freshness, and attempts to extract the publisher page with Trafilatura. RSS text provides a fallback when page extraction is unavailable. Shared cleaning normalizes titles and bodies, removes markup and known boilerplate, and keeps the source article associated with its metadata. PostgreSQL stores the working records and derived state; CSV files provide inspection and annotation exports.

The semantic processing stage uses `intfloat/multilingual-e5-base` to produce normalized 768-dimensional embeddings from article representations that weight headlines more heavily than long bodies. The NER path prefers a local fine-tuned MuRIL checkpoint when configured and available, with `Babelscape/wikineural-multilingual-ner` as a fallback. Entity normalization and linking support downstream analysis. Event clustering applies DBSCAN to cosine distances, along with publication-date constraints and a bounded reduction in distance for articles with overlapping typed entities. A deterministic complete-link refinement splits clusters when their cross-pairs fail the distance or time constraints. Small groups may remain noise rather than being forced into a multi-source event.

The topic stage uses E5 embeddings and Logistic Regression as the selected supervised path. An E5-plus-NER feature experiment is available, while multilingual zero-shot classification and bilingual rules serve as runtime fallbacks when supervised inference cannot be used. Article summaries are generated in the source language with `csebuetnlp/mT5_multilingual_XLSum` or a configured local LoRA adapter. If model generation fails, produces the wrong language, or is not sufficiently grounded, the system can select source sentences as an extractive fallback. Event summaries are merged from persisted member-article bullets. FastAPI serves event and article details to a Next.js interface supporting English and Tamil presentation.

Training and evaluation are separate from routine ingestion. Human-reviewed NER spans, topic labels, event-pair judgments, and summary references should be collected and versioned as evaluation assets. Model selection should use fixed, event-disjoint splits and report language-specific metrics. If the product adds source-orientation comparison or blindspot detection, that should be a separate analysis layer with documented label provenance and explicit uncertainty, not a factuality model inferred from the current NER or clustering outputs.

## Justification of Architecture Choice

The sequential pipeline matches the dependencies in the task: article text must be extracted and normalized before entity extraction and embedding; clustering must identify event membership before event summaries can be merged; and the API should serve persisted results rather than run large models for each page request. Persisting outputs makes ordinary reading faster and keeps the displayed result tied to a reproducible processing run.

PostgreSQL is used as the central source of truth because the application needs both relational provenance and derived model outputs. Keeping source identity, article text, entities, embeddings, topics, cluster IDs, and summary state together simplifies updates and traceability. The CSV export gives researchers an accessible path for inspection and annotation without replacing the database as the live store.

Multilingual E5 is selected because the product needs semantic representations across Tamil and English and because a single-vector embedding can support similarity and clustering [2]. Headline weighting emphasizes event identity, while body chunking reduces the effect of long articles. This is a reasonable implementation choice, not proof of cross-language clustering quality; the evaluation set must include cross-language pairs.

DBSCAN is suitable for a stream with an unknown and changing number of events and can leave unrelated or isolated stories unclustered [3]. The date guard narrows plausible event relationships, and typed-entity overlap supplies corroborating evidence without allowing shared names alone to merge semantically unrelated stories. Complete-link refinement addresses one known weakness of density-connected clustering. The poor current positive-pair recall shows that these safeguards and parameters still require empirical tuning.

MuRIL is a reasonable NER starting point for Tamil because it was designed around Indian-language representation [4]. E5 plus Logistic Regression is comparatively compact for topic assignment, and the experiment selection gate avoids enabling a more complex NER feature fusion without adequate measured gain. mT5 offers a multilingual generation baseline [5], while source-language checks and extractive fallback support graceful operation. Since the summarization path is unmeasured, its architecture choice remains provisional pending reviewed evaluation.

Finally, separating the FastAPI serving layer from batch inference lets the user interface remain responsive and avoids requiring model downloads or GPU inference for every page request. The current scripts and daemon support local execution and incremental processing, which fit a research prototype where data and models need to be inspected and revised.

## Baselines Comparison

The saved comparisons are limited to those for which the repository contains reproducible result artifacts.

For topic classification, E5 embeddings with Logistic Regression are the selected baseline. On the saved 500-row bilingual experiment, with 100 held-out rows, E5-only achieved cross-validation macro F1 of 0.5623, held-out macro F1 of 0.4806, and held-out accuracy of 0.49. E5 plus NER features achieved cross-validation macro F1 of 0.5634, held-out macro F1 of 0.4496, and accuracy of 0.46. The fusion gain in cross-validation was 0.0011, below the configured 0.010 selection threshold, so E5-only remains selected. These labels may be weak suggestions; review status is not recorded.

For NER, the current fine-tuned MuRIL path has a saved evaluation, but the repository has no comparable gold-based score for the WikiNeural fallback. The latest MuRIL run reports macro span F1 of 0.8815 against automatically generated labels. This is not a fair numerical comparison with the fallback, and it should not be described as human-verified accuracy.

For event clustering, the saved evaluation covers 5,000 reviewed same-language pairs, split evenly between English and Tamil. The set is balanced, so a 50% pair-accuracy reference is the chance-level comparison for random binary predictions. The system reaches 0.5424 English pair accuracy and 0.5400 Tamil pair accuracy, only modestly above that reference. Its positive-class precision is high but recall is low, and no alternative clustering model has a saved score on the same frozen pair set.

For summarization, the implementation supports an mT5-based abstractive path and an extractive fallback, but no human reference summaries or result scores are saved. There is therefore no measured baseline ranking. The same limitation applies to the available embedding alternatives and optional translation helper: their implementations do not constitute completed benchmark comparisons.

## Results

The results below are the saved scorecard values available in the repository as of 16 October 2026.

Named entity recognition: the latest MuRIL run reports combined exact-span precision of 0.8534, recall of 0.9123, macro F1 of 0.8815, micro F1 of 0.8607, and token accuracy of 0.9672 over 7,529 entity instances. Tamil macro F1 is 0.8175 and English macro F1 is 0.9215. EVENT has zero validation support and therefore has no measured score. The validation basis is explicitly described as automatically generated weak labels rather than human-reviewed ground truth.

Topic classification: on 500 bilingual examples across 11 topics, the selected E5-plus-Logistic-Regression model achieved held-out macro F1 of 0.4806 and accuracy of 0.49. The held-out English macro F1 was 0.3962 and Tamil macro F1 was 0.5519. The E5-plus-NER experiment did not pass the configured selection gate and had lower held-out macro F1 and accuracy. The annotation review state is unknown.

Event clustering: on the latest set of 5,000 reviewed same-language article pairs, Tamil pair accuracy was 0.5400, same-event precision 0.7101, same-event recall 0.1352, same-event F1 0.2272, and binary macro F1 0.4499. English pair accuracy was 0.5424, same-event precision 0.8630, same-event recall 0.1008, same-event F1 0.1805, and binary macro F1 0.4315. The results indicate that many labeled same-event pairs are not linked by the current clustering output.

Summarization: no automatic or extractive summary scores are saved. The reference annotation file is still an empty template. ROUGE-1, ROUGE-2, ROUGE-L F1, and chrF are implemented, but their absence of result values means summarization quality is unmeasured.

Embeddings and translation: the project uses multilingual E5 for semantic clustering, and an optional NLLB translation helper exists. No saved embedding benchmark or translation evaluation was found. No comparative performance claim is made for these components.

## Discussion of Results

The results show that the project has a working model and pipeline evaluation framework, but the evidence varies in strength. The NER score is encouraging as a measure of agreement with the automatic labeler, especially in English, but weak labels can share the teacher's errors and omit phenomena that were not encoded in the annotation rules. The language difference also suggests that a single combined score would hide a meaningful Tamil-English performance gap. A reviewed gold set with entity-level support, including EVENT examples, is needed before interpreting the score as deployed quality.

Topic classification is modest on the saved held-out data. Adding NER features did not provide a useful enough cross-validation gain and reduced held-out macro F1 and accuracy, so retaining E5-only is supported by the project's selection rule. The split has only 50 held-out examples per language, labels may be weak, and no seed-based variance or confidence interval is reported. More reviewed examples, especially for English and underrepresented classes, are necessary before deciding whether a different model is better.

Event clustering has the clearest operational shortcoming: the current system has low same-event recall for both languages, despite fairly high precision when it does predict a positive match. On a balanced pair set, its accuracy is only slightly above the 50% chance reference. This suggests conservative thresholds and/or embedding similarity limits are missing many valid matches. Any tuning should report recall and macro F1 as well as precision and should use the same frozen reviewed pairs to keep comparisons meaningful. The available data does not establish cross-language quality.

Summary generation is an implemented user-facing capability but not an evaluated research result. ROUGE and chrF can measure reference overlap once bilingual references exist, while a human review should assess factual support, coverage, and language quality. An extractive fallback can reduce unsupported paraphrasing, but it can still omit important context and should be evaluated on the same examples as mT5.

The current evidence does not support treating topic labels, source orientation metadata, or cluster membership as evidence of factuality or political bias. A future coverage-comparison feature should report which sources and articles support each displayed observation, handle sparse or uneven coverage, and allow readers to inspect the originals. This is particularly important when one publisher's feed is unavailable or an extractor captures only part of a page.

## Conclusion

Veritas Lens implements an end-to-end bilingual news pipeline that collects English and Tamil articles, preserves their provenance, extracts entities, builds multilingual embeddings, groups candidate event coverage, assigns topics, persists source-language bullet summaries, and serves event views through an API and web application. Its architecture combines established multilingual models and density-based clustering with application-specific controls for time, entities, fallback behavior, and traceability.

Current evidence supports reporting the exact saved evaluation results, but not broad claims about verified NER accuracy, topic accuracy, cross-language event detection, summary quality, or outlet bias. The highest priority next step is to build reviewed, language-balanced evaluation sets: gold BIO spans for NER, corrected topic labels, cross-language same-event pairs, and human reference summaries. The clustering system should be tuned against its low recall, and any source-orientation or blindspot analysis should be developed with an explicit, auditable labeling methodology. This will turn the current integrated prototype into a system whose user-facing comparisons can be evaluated with clear evidence.

## References

[1] Jan Rupnik, Andrej Muhič, Gregor Leban, Blaž Fortuna, and Marko Grobelnik. 2017. “News Across Languages: Cross-Lingual Document Similarity and Event Tracking.” Proceedings of the Twenty-Sixth International Joint Conference on Artificial Intelligence, 5050–5054. https://doi.org/10.24963/ijcai.2017/720

[2] Liang Wang, Nan Yang, Xiaolong Huang, Linjun Yang, Rangan Majumder, and Furu Wei. 2024. “Multilingual E5 Text Embeddings: A Technical Report.” arXiv:2402.05672. https://arxiv.org/abs/2402.05672

[3] Martin Ester, Hans-Peter Kriegel, Jörg Sander, and Xiaowei Xu. 1996. “A Density-Based Algorithm for Discovering Clusters in Large Spatial Databases with Noise.” Proceedings of the Second International Conference on Knowledge Discovery and Data Mining, 226–231. https://www.aaai.org/Papers/KDD/1996/KDD96-037.pdf

[4] Simran Khanuja, Diksha Bansal, Sarvesh Mehtani, Savya Khosla, Atreyee Dey, Balaji Gopalan, Dilip Kumar Margam, Pooja Aggarwal, Rajiv Teja Nagipogu, Shachi Dave, Shruti Gupta, Subhash Chandra Bose Gali, Vish Subramanian, and Partha Talukdar. 2021. “MuRIL: Multilingual Representations for Indian Languages.” arXiv:2103.10730. https://arxiv.org/abs/2103.10730

[5] Linting Xue, Noah Constant, Adam Roberts, Mihir Kale, Rami Al-Rfou, Aditya Siddhant, Aditya Barua, and Colin Raffel. 2021. “mT5: A Massively Multilingual Pre-trained Text-to-Text Transformer.” Proceedings of the 2021 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies, 483–498. https://doi.org/10.18653/v1/2021.naacl-main.41

[6] Chin-Yew Lin. 2004. “ROUGE: A Package for Automatic Evaluation of Summaries.” In Text Summarization Branches Out, 74–81. Association for Computational Linguistics. https://aclanthology.org/W04-1013/

[7] Alexander Ratner, Stephen H. Bach, Henry Ehrenberg, Jason Fries, Sen Wu, and Christopher Ré. 2017. “Snorkel: Rapid Training Data Creation with Weak Supervision.” Proceedings of the VLDB Endowment 11(3): 269–282. https://doi.org/10.14778/3157794.3157797
