# Meiporul — Project Understanding and Revision Guide

**Prepared:** 19 October 2026  
**Project name:** Meiporul (also called Veritas Lens in older code and documents)  
**Purpose of this report:** explain the project as it exists in this repository, in execution order, and distinguish implemented behavior, experiments, evidence, and planned work.

> This report is based on the current source tree, configuration files, Git history, saved evaluation artifacts, and local data-export metadata. It does not claim that the external feeds, database, model downloads, GPU setup, or full end-to-end pipeline were run while writing this document. The active CSV snapshot is local data, not a live database query.

## 1. The project in one paragraph

Meiporul collects English and Tamil news through configured RSS feeds, extracts and cleans article text, stores source-linked records in PostgreSQL with pgvector, enriches articles with named entities and multilingual embeddings, groups similar coverage into events, assigns editorial topics, and stores source-language bullet summaries. A FastAPI service presents events and article timelines to a bilingual Next.js interface.

The original product idea is broader: help readers compare coverage and discover stories that receive uneven attention. The current repository builds the collection, event grouping, topic, summary, API, and reader interface foundations. It does **not** yet implement a validated political-bias score, a blindspot detector, or perspective-by-perspective framing analysis.

## 2. How to read the project’s history

The repository has accumulated several layers of documentation. They describe different stages and should not be treated as equally current:

- The root **README.md** and **REPORT.md** describe the current local pipeline.
- **src/backend/docs/model_evaluation_and_comparison.md** is the most careful saved scorecard and caveat list.
- **src/backend/docs/TODO.md** tracks validation still needed.
- **pre_requisites.md** and older parts of **src/backend/docs/JOURNAL.md** are design and learning notes. They contain ideas such as a fully Dockerized deployment, blindspot scoring, and richer bias comparison that are not all implemented.
- **src/template_frontend_backup/**, patch scripts, archives, and old CSV exports preserve earlier development work. They are not the main runtime path.

The name changed from Veritas Lens to Meiporul (“Eye of Truth”) in the October 2026 history. Some older reports and API metadata still say Veritas Lens; this is naming drift rather than a separate application.

## 3. End-to-end flow

~~~mermaid
flowchart LR
    A[Configured Tamil and English RSS feeds] --> B[Fetch and deduplicate]
    B --> C[Extract article page or use RSS fallback]
    C --> D[Clean, normalize, detect language]
    D --> E[(PostgreSQL and pgvector)]
    E --> F[NER and entity linking]
    F --> G[Multilingual E5 embeddings]
    G --> H[DBSCAN event clustering]
    H --> I[Topic assignment]
    I --> J[Article bullet summaries]
    J --> K[Event summary merge and event export]
    K --> L[FastAPI event endpoints]
    L --> M[Next.js bilingual interface]
~~~

PostgreSQL is the working source of truth. The CSV files are convenient exports for inspection and annotation; the pipeline does not treat the canonical CSV as a replacement for the database. The frontend refreshes event data while open, while the data pipeline runs separately.

## 4. Repository map

| Path | Responsibility |
|---|---|
| **scripts/** | Supported root-level commands for fetching, cleaning, enrichment, training, summaries, and local services |
| **src/backend/config/** | Main feed list and bilingual topic taxonomy |
| **src/backend/ingestion/** | Celery-era RSS task path and shared article cleaning utilities |
| **src/backend/scripts/** | Standalone feed fetcher, database utilities, backfills, and shell workflows |
| **src/backend/models/database.py** | SQLAlchemy models, PostgreSQL engine, pgvector setup, additive schema updates |
| **src/backend/ner_pipeline/** | Runtime NER, normalization, entity linking, weak-label preparation, MuRIL fine-tuning |
| **src/backend/semantic_processing/** | Embeddings, DBSCAN event grouping, topic model selection, event export |
| **src/backend/summarization/** | Summary inference, grounding checks, persistence, label preparation, LoRA training |
| **src/backend/evaluation/** | Current metric code, annotation templates, clustering results |
| **src/backend/docs/** | Current evaluation interpretation, architecture notes, historical journal, plots |
| **src/frontend/** | Active Next.js app, event list/detail pages, components, styles |
| **src/template_frontend_backup/** | Earlier frontend prototype retained for reference |
| **flow_chart/** | Pipeline diagrams and source scripts for those diagrams |
| **evaluation/** | Older top-level experiments and outputs; distinguish them from backend evaluation |
| **src/backend/data/** | Local data exports and annotation sheets; ignored by Git |
| **output/pdf/** | A previously generated PDF report |

The main active backend modules are the implementation files named above. Files under **scripts/patches/** and **src/backend/scripts/archive/** are one-off repair history, not steps in the ordinary pipeline.

## 5. Configuration and local runtime

### 5.1 Required local pieces

The documented development path expects:

- Python **3.10.10**, as recorded in **.python-version**.
- Dependencies from **requirements.txt**.
- A running PostgreSQL database with the pgvector extension available.
- A local **.env** file for database connection and model/pipeline settings.
- Node.js and npm for the frontend under **src/frontend/**.

The root scripts load simple key/value entries from **.env**, preserve environment variables already supplied by the caller, activate the project virtual environment when present, and add **src/** to Python’s import path. Database credentials are not reproduced in this report.

There is no current root Docker Compose stack. Git history records an early Docker and GPU-container attempt that was removed after local GPU/machine problems. The current documented operation is local PostgreSQL plus shell scripts and a separate frontend/backend process.

### 5.2 Main settings

The repository and local environment use settings in these groups:

| Group | Important settings | Current documented/default behavior |
|---|---|---|
| Database | DATABASE_URL, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB | PostgreSQL on localhost by default; application initializes pgvector and required tables |
| Embeddings | EMBEDDING_MODEL_NAME, EMBEDDING_DEVICE, EMBEDDING_BATCH_SIZE, HEADLINE_VECTOR_WEIGHT | multilingual-e5-base, 768 dimensions; local environment requests CUDA |
| Clustering | DBSCAN_EPS, DBSCAN_MIN_SAMPLES, CLUSTER_MAX_GAP_DAYS, CLUSTER_MAX_ARTICLES, CLUSTER_MIN_PAIRWISE_SIMILARITY | Code defaults include eps 0.12, min samples 2, five-day date gap, and bounded cluster size; pairwise semantic/entity guards also apply |
| NER | NER_PREFER_FINETUNED_MODEL, NER_ALLOW_TEACHER_FALLBACK, NER_MIN_CONFIDENCE, NER_BATCH_SIZE | Prefer local MuRIL when available; permit WikiNeural fallback if configured |
| Topics | TOPIC_CLASSIFIER_BACKEND, TOPIC_ZERO_SHOT_MODEL, TOPIC_* thresholds | Auto-select saved supervised classifier when loadable, then fall back to multilingual zero-shot and rules |
| Summaries | SUMMARY_MODEL_NAME, SUMMARY_BASE_MODEL, SUMMARY_FINETUNED_MODEL_PATH, SUMMARY_PREFER_FINETUNED, SUMMARY_DEVICE | Base is multilingual mT5 XLSum; prefer a local fine-tuned adapter if present; current configured adapter path has no checkpoint in this checkout |
| Daemon | PIPELINE_INTERVAL_MINUTES | Shell daemon defaults to a five-minute cycle |

The tracked **.env.example** is a starting template, not the live configuration. The actual **.env** is ignored by Git. Record changed values in a safe, non-secret configuration note when reproducing an experiment.

### 5.3 Feed sources

Both **src/backend/config/sources.yaml** and **src/backend/ingestion/config/sources.yaml** contain the same 18 source definitions:

- **15 enabled:** 8 English sources and 7 Tamil sources.
- **3 disabled:** Asianet Tamil and the Tamil and English Google News aggregators.
- Enabled publishers include The Hindu, NDTV, Times of India, BBC Tamil, Dinamani, Indian Express, One India Tamil, MyKhel Tamil, News18 (English and Tamil), Republic TV, Vikatan, ABP Nadu, Hindustan Times, and Livemint.

Each entry has outlet and language metadata, homepage, one or more RSS URLs, enablement, polling/rate-limit metadata, category, and source-orientation bucket/confidence fields. Those orientation values are configuration metadata only: the current event API and UI do not display them or compute coverage-by-orientation analysis. The values should be treated as project labels whose sourcing and validation need documentation before public interpretation.

The two source YAML files are currently byte-identical, but they exist because the standalone and Celery-era ingestion paths resolve configuration from different directories. Keep them synchronized or consolidate the paths deliberately.

### 5.4 Topic taxonomy

**src/backend/config/topic_taxonomy.yaml** defines 11 topic IDs, each with English and Tamil labels, descriptions, and keyword lists:

1. Tamil Nadu governance
2. India governance
3. World affairs
4. Crime and justice
5. Business and economy
6. Public services and incidents
7. Health, science and environment
8. Education and employment
9. Sports
10. Technology and telecom
11. Other current affairs

This is an editorial taxonomy for assigning each article one topic. It is not a political-orientation taxonomy.

### 5.5 Local artifacts and reproducibility

A local export of **src/backend/data/trafiltura_preprocessed.csv**, last modified 17 October 2026, contains **6,769 rows**: 3,686 English and 3,083 Tamil articles from 13 outlet slugs. It has 113 rows without a topic. This is a workspace snapshot, not a count of the current database or feed inventory.

Data exports, model checkpoints, generated evaluation CSV/JSON results, frontend dependencies, and **.env** are ignored by Git. Some important local runtime artifacts are therefore present in this checkout but not guaranteed to exist after a clean clone:

- **src/frontend/src/lib/api.js** is imported by the active pages but is ignored by the broad root **lib/** rule.
- **src/frontend/src/lib/db.js** is also local-only and appears unused by the active pages.
- The fine-tuned NER checkpoint and MuRIL topic checkpoint are ignored model outputs.
- Topic model selection and metric JSON files are local ignored artifacts.
- The large article dataset and evaluation outputs are local-only.

Before revising or sharing the project, decide which of these should be tracked, regenerated, or documented as required setup artifacts. In particular, a clean clone may not build the active frontend until its API helper is restored.

## 6. Pipeline, stage by stage

### Stage 1 — Fetch RSS and prevent duplicates

The supported standalone runner is **src/backend/scripts/fetch_rss_standalone.py**, exposed through **scripts/fetch_rss.sh**. It reads the main feed configuration, fetches enabled feeds, checks freshness and usable content, and stores accepted articles in PostgreSQL.

The fetch path uses feed IDs, canonical URLs, content hashes, and GUIDs to avoid repeated articles. It fetches publisher pages with Trafilatura where possible and falls back to RSS description/content when extraction is unavailable or unsuitable. Image and publication metadata are retained when available. Extractor method and quality are stored for provenance.

There is also a Celery-era path in **src/backend/ingestion/tasks/fetch_feed.py**. It has separate task scheduling and reads the mirrored ingestion source configuration. The root one-shot workflow and shell daemon use the standalone/shell route; Celery is an alternative/older ingestion route, not the same complete end-to-end runner.

### Stage 2 — Clean and normalize text

Shared logic in **src/backend/ingestion/tasks/text_cleaning.py**:

- strips HTML and normalizes whitespace and Unicode;
- cleans titles and removes duplicated title fragments;
- detects/normalizes English and Tamil text and timestamps;
- removes configured junk, boilerplate, and non-news content;
- applies outlet-specific cleanup rules for problematic publisher markup;
- extracts dateline locations and normalizes political-party spellings;
- checks that the resulting title/body is usable.

The clean article is stored in a structured headline/body representation so CSV serialization does not depend on line splitting. When cleaned content changes, downstream derived values can be invalidated so old embeddings, clusters, and summaries are not silently reused.

### Stage 3 — Persist the source record and export it

**src/backend/models/database.py** defines the principal tables:

- **outlets** and **rss_feeds** hold publisher and feed metadata;
- **feed_runs** records ingestion activity;
- **articles** stores identity, source, raw and clean text, language, date, extraction metadata, topic, entities, embedding, cluster link, and summaries;
- **news_clusters** stores event-level representative data and summaries;
- **clustering_runs** records clustering parameters and corpus counts;
- **article_clusters** preserves run-specific article-to-cluster membership.

The database initializer creates pgvector and tables, then applies additive changes required by the current ORM, including summary/topic columns. It also removes a retired semantic-text-hash column. This is a small in-code migration mechanism, not a complete versioned migration framework.

The canonical export is **src/backend/data/trafiltura_preprocessed.csv**. It includes article provenance and fields such as raw/clean text, topic and confidence, NER JSON, image, cluster ID, vector serialized as JSON, and summary bullets. **raw_processed.csv** is a staging/older ingestion export; do not treat it as the newest enriched dataset.

### Stage 4 — Extract and normalize named entities

Runtime NER is in **src/backend/ner_pipeline/zero_shot/nlp_pipeline.py**. When enabled and available, the local fine-tuned **google/muril-base-cased** checkpoint is preferred. The fallback is **Babelscape/wikineural-multilingual-ner**. Post-processing includes confidence filtering, entity-label normalization, gazetteer/alias recovery, contextual rules, Tamil case-suffix handling, and entity linking using local gazetteer/knowledge-graph data.

The intended entity categories include PERSON, ORGANIZATION, LOCATION, EVENT, and DATE. NER output and linked forms are stored on article records. Downstream clustering uses typed entity overlap as supporting evidence, not as a substitute for semantic similarity.

The training workflow prepares English and Tamil corpora from the canonical export, creates or uses BIO-labelled train/validation data, and fine-tunes MuRIL. The checked-in corpora and JSONL training/validation files are not equivalent to a reviewed gold benchmark: the saved validation run explicitly used automatic weak labels.

### Stage 5 — Encode articles as multilingual vectors

**src/backend/semantic_processing/embedding_service.py** uses **intfloat/multilingual-e5-base** by default. It forms a headline-weighted representation (default headline weight 0.65), chunks long bodies, normalizes vectors, and stores 768-dimensional embeddings plus model name and timestamp. It re-embeds when required inputs or model identity change.

The project initially tried Tamil-ai’s Tamil embedding model. E5 became the current model for the shared English/Tamil semantic pipeline. A benchmark module describes comparisons with E5 and BGE-M3, but its current model registry contains only Tamil-ai and no saved comparable benchmark result is present. Therefore, E5 is the chosen operational model, not a demonstrated benchmark winner.

### Stage 6 — Group articles into events

**src/backend/semantic_processing/clustering_service.py** computes cosine distances and uses DBSCAN, normally with eps 0.12 and min_samples 2. The implementation also:

- applies publication-date compatibility limits;
- uses typed NER overlap only as a bounded distance adjustment when semantic similarity is already adequate;
- applies entity-sensitive minimum similarity guards;
- performs deterministic complete-link refinement to split transitive DBSCAN chains that fail pairwise cohesion checks;
- limits cluster size and retains unassigned/noise articles as standalone stories;
- reuses prior event IDs when a new cluster matches an existing event centroid closely enough.

The multilingual embedding space makes cross-language comparison possible, but the saved clustering evaluation is same-language only and the interface requests language-specific article sets. Validate cross-language event behavior separately before claiming it as a measured capability.

Clustering is sensitive to distance thresholds and article quality. The saved human-pair results show that current settings are conservative: they identify relatively few same-event pairs. See the evaluation section below.

### Stage 7 — Assign editorial topics

Topic classification is implemented in **src/backend/semantic_processing/topic_classifier.py** and **topic_modeling.py**. The candidate paths include:

- E5 article vectors with Logistic Regression;
- E5 plus typed NER features with Logistic Regression;
- an experimental fine-tuned MuRIL classifier;
- multilingual zero-shot inference;
- bilingual keyword/rule fallback and abstention to Other.

The saved runtime selection is **E5 plus Logistic Regression**, selected from a 500-row bilingual experiment. The E5+NER candidate is selected only if its cross-validation macro-F1 gain clears a configured 0.010 threshold. It did not. Event topic is derived from member article topics by majority vote, with ties going to Other.

The classifier weights are tracked, but the selection metadata and experiment JSON are ignored local files, so the saved model choice and score trail are not fully portable in a clean checkout.

### Stage 8 — Generate and persist bullet summaries

The active summarization code lives in **src/backend/summarization/**. It uses a local LoRA adapter if available and preferred; otherwise it loads **csebuetnlp/mT5_multilingual_XLSum**. The current local adapter path is configured but no summarizer checkpoint is present in this checkout.

The inference path handles Tamil and English separately, chunks long inputs, cleans output into bullets, checks language and source grounding, removes redundant points, and falls back to extractive source sentences if generation fails or is not sufficiently supported. Summary bullets are cached/persisted with content/model hashes so unchanged articles do not need to be regenerated on every cycle.

Event summaries are merged deterministically from persisted article bullets, deduplicated, and saved on the event record. This means event-page requests can return stored summaries without starting model inference. Summary output remains in the article/event language; embeddings do not translate text.

Training utilities prepare a reviewed bilingual summary-label sheet and fine-tune mT5 with LoRA. The trainer requires at least 20 examples per language and keeps event groups together across train/validation split. This training path exists, but no trained summarizer artifact or scored summary evaluation is recorded here.

### Stage 9 — Export event representations and serve the API

The pipeline can build **events_representation.csv** through **src/backend/semantic_processing/generate_events.py**, then export the enriched article dataset again.

FastAPI lives in **src/backend/api.py** and exposes:

| Endpoint | Purpose |
|---|---|
| GET /events/?lang=en or ta | Event feed for one language, with title, topic, summary, source/article counts, articles, and breaking status |
| GET /events/{event_id}?lang=en or ta | One event and article timeline, including normalized event/article entities |
| GET /metadata | Model/taxonomy metadata |
| GET /summarizer/status | Whether the summary model is configured/loaded |

The API filters invalid or stale cluster assignments, derives a representative article from the vector medoid, and uses stored summaries or a cheap extractive fallback. CORS currently allows all origins, appropriate only for a local prototype unless deployment policy is revisited. The event payload has a coverage field, but it is currently empty; it is not a working perspective/coverage analysis.

### Stage 10 — Render the bilingual interface

The active app is under **src/frontend/** and uses Next.js 16 with React 19. The home page fetches English or Tamil events, groups them by topic, provides client-side text search and date-range filtering, highlights multi-source breaking events, and refreshes every 60 seconds. Event pages show a summary, topic, article timeline, source links, timestamps, read-time estimates, and extracted people/organizations/locations/events/dates. Language switching and a reader-mode theme toggle are also included.

This is a local prototype, not a deployed service. The UI does not currently show source-orientation badges, coverage-balance charts, blindspots, or side-by-side framing analysis.

## 7. How to run the implemented paths

### Install and configure

~~~bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
~~~

Set database and local model choices in **.env**, then start PostgreSQL with pgvector. CUDA use depends on the installed PyTorch build and local driver; use a supported CPU path if GPU inference is not available.

### Run a complete one-shot cycle

~~~bash
./scripts/run_pipeline.sh
~~~

The root runner fetches feeds, normalizes/exports the dataset, runs NER, creates embeddings and clusters, classifies topics, persists summaries, and exports the results. Useful supported options:

- **--limit N** caps the RSS fetch for a small run.
- **--refresh-existing** recomputes NER and embeddings for existing records, reclassifies topics, and forces summary regeneration.
- **--train-ner** prepares the training data and runs the longer MuRIL fine-tuning step before inference. Use only after reviewing the labels.

### Start local services

Run these in separate terminals after PostgreSQL is available:

~~~bash
./scripts/start_backend.sh
./scripts/start_frontend.sh
~~~

The backend defaults to port 8000 and the frontend to port 3000. The frontend API helper uses API_URL or defaults to localhost:8000.

### Run the shell daemon

~~~bash
./scripts/start_daemon.sh
~~~

The daemon loops through ingestion and enrichment, defaults to five minutes, and uses a process lock to prevent duplicate loops. The browser’s 60-second refresh and the pipeline interval are independent.

### Prepare and train optional models

- Topic annotation template: **scripts/prepare_topic_labels.sh**, followed by **scripts/train_topic_classifier.sh** with reviewed labels.
- Summary annotation template: **scripts/prepare_summary_labels.sh**, then **scripts/train_summarizer.sh** with human-authored bullets and event groups.
- NER data preparation/training: **scripts/prepare_ner_data.sh** and **scripts/train_ner.sh**.

Training is an offline/research action, not part of the standard daily pipeline.

### The Celery path

**src/backend/ingestion/main.py** configures Redis, a Celery worker, and Beat schedules for RSS polling every five minutes and embedding work every two minutes. This path is retained in the repository, but it is not the same as the supported root one-shot/daemon flow: it does not orchestrate the full NER → clustering → topic → summaries → export sequence. Choose one scheduler architecture deliberately before deployment rather than assuming both are active together.

## 8. Experiments and engineering decisions

The following timeline condenses the Git history and project notes. It describes the development path, not a claim that every experiment became a production feature.

| Period | What was tried or built | Outcome / current relevance |
|---|---|---|
| 2–6 September 2026 | Reframed the design as a Tamil-first news aggregator; added PostgreSQL/pgvector planning, source YAML, RSS ingestion, Celery/Redis tasks, CSV exports, and data-integrity checks | Established source ingestion and database direction |
| 8 September | Tried Tamil-ai embeddings and a Docker Compose GPU setup | Docker/GPU experiment was removed after local machine issues; the codebase shifted to local execution |
| 9–14 September | Added a shell daemon, cleanup, source-specific filtering, URL/deduplication fixes, and semantic clustering | The modular local pipeline became the practical operating route |
| Mid-September to early October | Built weakly supervised bilingual NER data, fine-tuned MuRIL, added Tamil morphology/gazetteer handling, and iterated DBSCAN and article cleanup | MuRIL is preferred when its local checkpoint exists; evaluation remains teacher/rule agreement |
| Early October | Added the bilingual editorial topic taxonomy; compared E5-only and E5+NER topic models; expanded event-pair evaluation | E5-only remains selected; NER fusion did not meet its selection gate |
| 10–11 October | Tightened cluster cohesion and saved NER/topic/clustering reports and plots | Better diagnostics; clustering still has low same-event recall |
| 15 October | Added persisted bilingual bullet summaries, summary label/training utilities, service startup scripts, and UX refinements | Summarization is implemented as a prototype but lacks human-reference scores |
| 17–18 October | Added Meiporul flow diagrams/results documentation, removed Twitter handles from summary output, and adjusted event-card ordering/layout | Recent product polish and learning documentation |

### Approaches that remain experiments or partial paths

- **Embeddings:** Tamil-ai was tried earlier; multilingual E5 is current. The intended three-model benchmark is incomplete in the checked-in benchmark registry and has no saved results.
- **NER:** MuRIL fine-tuning and a WikiNeural fallback are present. Auto-annotation and gazetteer labels are useful for bootstrapping, but they are not human truth.
- **Topics:** keyword rules, multilingual zero-shot, supervised E5, E5+NER, and MuRIL were explored. Only the E5 comparison has a saved comparable scorecard; no saved comparable MuRIL or fallback metrics exist.
- **Clustering:** the implementation evolved from simple semantic grouping toward date/entity guards, complete-link splitting, and stable ID reuse. The latest scored result is conservative and misses many positive event pairs.
- **Summarization:** mT5 inference, extractive fallback, grounding checks, and LoRA fine-tuning code exist. Human-reference evaluation and a trained adapter are absent.
- **Translation:** **src/backend/translator.py** contains an optional NLLB helper. It is not part of the event-summary pipeline and has no saved quality evaluation.
- **Bias/coverage analysis:** source orientation fields and old plans exist, but no validated blindspot or coverage-by-orientation feature is connected to the API/UI.

## 9. Evaluation: what the numbers mean

Saved component results are not equivalent to end-to-end product validation. Each result must be read together with its dataset size and label source.

### 9.1 NER — MuRIL on automatic weak labels

Latest detailed run: **11 October 2026**, using **google/muril-base-cased**.

| Slice | Precision | Recall | Macro F1 | Micro F1 | Token accuracy | Entity support |
|---|---:|---:|---:|---:|---:|---:|
| Combined English + Tamil | 0.8534 | 0.9123 | **0.8815** | 0.8607 | 0.9672 | 7,529 |
| English | 0.9040 | 0.9401 | **0.9215** | 0.9057 | 0.9780 | 4,470 |
| Tamil | 0.7728 | 0.8696 | **0.8175** | 0.7970 | 0.9536 | 3,059 |

Combined entity F1: PERSON 0.8578, ORGANIZATION 0.8135, LOCATION 0.8773, DATE 0.9775. EVENT has zero validation support and is therefore **not evaluated**.

**Caveat:** validation labels were automatically generated and explicitly marked “not human-reviewed ground truth.” These scores measure agreement with the teacher/rule labels, not verified real-world entity accuracy. Token accuracy is secondary because outside-entity tokens dominate. The fallback NER model has no comparable saved precision/recall/F1 result.

### 9.2 Topic classification — 500 bilingual examples

The saved experiment has 500 rows, 250 per language, and 11 taxonomy classes. Review status for the topic labels is not recorded; suggested labels may be weak labels.

| Candidate | Five-fold CV macro F1 | Held-out macro F1 | Held-out accuracy | English held-out macro F1 | Tamil held-out macro F1 |
|---|---:|---:|---:|---:|---:|
| E5 + Logistic Regression | 0.5623 | **0.4806** | **0.49** | 0.3962 | 0.5519 |
| E5 + NER + Logistic Regression | **0.5634** | 0.4496 | 0.46 | 0.3372 | 0.5519 |

E5+NER improved cross-validation macro F1 by only **0.0011**, below the configured **0.010** minimum, and was worse on the held-out split. E5-only is selected. These are weak/uncertain-label estimates rather than confirmed quality on a human-reviewed benchmark. The MuRIL topic artifact has no saved comparable results.

### 9.3 Event clustering — reviewed article pairs

The latest saved evaluation uses **5,000 human-annotated same-language pairs**: 2,500 Tamil and 2,500 English; each language has 1,250 same-event and 1,250 different-event pairs.

| Language | Pair accuracy | Same-event precision | Same-event recall | Same-event F1 | Binary macro F1 |
|---|---:|---:|---:|---:|---:|
| Tamil | 0.5400 | 0.7101 | 0.1352 | 0.2272 | **0.4499** |
| English | 0.5424 | 0.8630 | 0.1008 | 0.1805 | **0.4315** |

This is the clearest measured weakness: same-event recall is low (13.52% Tamil, 10.08% English). Because the pair set is balanced, accuracy near 0.5 is also weak. Tune for recall and macro F1 while checking false merges and event cohesion on the same frozen pair set.

### 9.4 Summarization, embedding, and translation evaluation

| Component | Metrics available in code | Saved comparable result |
|---|---|---|
| Summarization | ROUGE-1/2/L F1 and character n-gram chrF by language; human factuality/coverage review is also needed | **None.** The summary annotation file contains only its header |
| Embeddings | Similarity distributions, cross-language nearest neighbors, precision-at-k diagnostics, encoding throughput | **None.** No saved model comparison; benchmark registry is incomplete |
| Translation | No project-level metric runner; possible BLEU/chrF or human adequacy evaluation could be added | **None.** NLLB helper has no reviewed test set |

The scorecard and reproducible artifact paths are in **src/backend/docs/model_evaluation_and_comparison.md**. Evaluation code and annotation formats are in **src/backend/evaluation/README.md**. An empty annotation template means “not measured,” not zero quality.

## 10. What is built, what is a prototype, and what is still a plan

| Area | State | Evidence / boundary |
|---|---|---|
| RSS feeds and article persistence | Implemented local pipeline | Standalone fetcher, YAML sources, PostgreSQL models, shell commands |
| Cleaning and outlet-specific repair | Implemented | Shared cleaning module and historical one-off repairs |
| Bilingual NER | Implemented inference and training paths | MuRIL checkpoint exists locally; measured against weak labels |
| Embeddings and event clustering | Implemented | E5, DBSCAN, date/entity guards, refinements, saved human-pair evaluation |
| Topic taxonomy and classification | Implemented prototype | E5-only selected; labels and scores need stronger human review |
| Bilingual summaries | Implemented prototype | mT5 inference/fallback/persistence; no scored human-reference results |
| FastAPI and Next.js reader | Implemented local prototype | Event list/detail, language switch, filters, summaries, entities |
| Source orientation metadata | Partially present | Config/database fields exist; currently not surfaced as a validated analytical result |
| Blindspot detection | Planned | No connected scoring algorithm or UI |
| Perspective/framing comparison | Planned | No evaluated comparison model or API feature |
| Cross-language event quality | Not established | Multilingual vector space exists; current saved eval is same-language |
| Containerized deployment | Not current | Early Docker/GPU setup was removed; no root Compose file |
| Monitoring, CI/CD, production security | Planned | No completed production deployment evidenced here |

## 11. Recommended next work, in dependency order

1. **Make the active checkout reproducible.** Track or regenerate the ignored frontend API helper. Decide which model/config artifacts belong in Git, which need download instructions, and which need a training command. Add a lockfile or pin a reproducible frontend dependency set.
2. **Freeze data and label provenance.** Version the topic labels, NER BIO data, event-pair annotations, taxonomy, model revisions, and evaluation splits. Record who reviewed labels and when.
3. **Improve event clustering against the existing pair set.** Compare threshold/guard variants on the same reviewed pairs. Report positive recall, precision, macro F1, language slices, and false-merge examples. Evaluate cross-language pairs separately.
4. **Create a human-reviewed bilingual NER test set.** Include every entity type and both languages; compare MuRIL with WikiNeural on identical examples using exact-span metrics.
5. **Review topic labels and add data.** Build a larger event-disjoint test set, then score E5, E5+NER, MuRIL, zero-shot, and rules on the same examples.
6. **Measure summary usefulness.** Add human reference bullets for both languages and compare mT5, any LoRA adapter, and extractive fallback on identical held-out event groups. Add factuality, source support, language correctness, and coverage review alongside ROUGE/chrF.
7. **Complete embedding and translation experiments only with task-specific test sets.** Use reviewed event retrieval pairs for embeddings and a reviewed parallel set for translation. Record model revisions, runtime, and hardware.
8. **Implement the original coverage-analysis goal with transparent inputs.** Document the source-orientation provenance and confidence first; then define a measurable event coverage calculation. Keep source orientation distinct from article factuality and article-level bias claims.
9. **Choose and harden one operating architecture.** Decide whether the shell daemon or Celery/Redis path is primary, then document retries, failure recovery, schema migrations, logging, backups, security, and resource requirements. Only after the local workflow is reproducible should container/deployment work resume.

## 12. Revision checklist

When changing this project, trace a data field through the whole chain:

~~~text
configuration → ingestion → cleaning → database → model output
              → event/export → API response → UI
~~~

For each model change:

- identify which source text and language are used;
- invalidate derived values when inputs or model versions change;
- save model/config/dataset identifiers with the result;
- compare against the same human-reviewed evaluation set;
- retain failure examples and per-language metrics;
- keep generated output linked to original articles and publishers.

For a pipeline change, check both root one-shot scripts and the shell daemon, because they orchestrate the flow through different wrappers. Check the Celery path separately if it is being used. For a UI change, confirm the API payload contains the fields the screen expects and remember that the active frontend API helper is currently an ignored local file.

## 13. Useful files to reopen first

- **README.md** — setup and supported commands
- **REPORT.md** — existing implementation narrative
- **src/backend/docs/model_evaluation_and_comparison.md** — saved metrics and caveats
- **src/backend/docs/TODO.md** — validation backlog
- **src/backend/config/sources.yaml** — active publisher/feed configuration
- **src/backend/config/topic_taxonomy.yaml** — editorial categories
- **src/backend/models/database.py** — persisted data model and schema initialization
- **src/backend/semantic_processing/clustering_service.py** — event assignment logic
- **src/backend/semantic_processing/topic_classifier.py** — runtime model selection and fallbacks
- **src/backend/summarization/common.py** — summary generation, validation, and fallback behavior
- **src/backend/api.py** — contract between database and frontend
- **src/frontend/src/app/page.jsx** and **src/frontend/src/app/events/[id]/page.jsx** — reader flows
- **scripts/run_pipeline.sh** and **src/backend/scripts/shell/run_semantics_and_ner.sh** — ordinary execution sequence
- **src/backend/evaluation/** — annotation formats and evaluators

---

**Current project summary:** Meiporul has a substantial local bilingual news-processing prototype from RSS acquisition through event pages. Its strongest next step is to make the checkout reproducible and improve human-reviewed evaluation—especially event recall, NER validity, topic-label quality, and summary factuality—before building coverage-bias conclusions on top of it.
