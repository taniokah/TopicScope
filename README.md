# TopicScope

**Topic-guided document collection summarization with local LLMs**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/taniokah/TopicScope/blob/main/TopicScope.ipynb)

[日本語](README_ja.md)

## Overview

TopicScope is an interactive research tool for exploring and summarizing large collections of English documents. It combines topic modeling, retrieval-augmented generation (RAG), and locally executable large language models (LLMs). Its goal is to reduce the generation workload while retaining useful information from the original documents.

The notebook supports LDA topic visualization with word clouds, four summarization methods, comparison of processing times, topic keyword coverage, source-article counts, LLM calls, and generation tokens, and export of generated summaries and measurements as JSON. Inference runs through Ollama within the Colab runtime, without an external LLM inference API or API key.

## Quick start

1. Click **Open in Colab** above.
2. Select a GPU runtime in **Runtime > Change runtime type**.
3. Select the `light` profile in the first code cell and run all cells in order.
4. Choose **CNN/DailyMail — 1,000 articles (Standard)** (preselected) and click **Load dataset**. You can also select 100, 5,000, all 11,490 articles, the synthetic smoke test, or upload your own documents.
5. Set **Topics K** and **Top r**, then click **Fit topics** to visualize the topics.
6. Select a summarization method, or **All four methods**, and click **Run summary**. The word clouds remain visible. In **4. Summary**, directly below **3. Summarization**, click a completed method’s button to read its full output. The selected method is highlighted and named above the summary. **5. Four-method comparison**, including the generation workload table, updates as each method finishes.
7. Click **Export JSON** to download the results.

**Interface language.** English (EN) is the default. Use the Language control above the demo to select 日本語 (JA) or switch back. The controls, dataset explanations, progress messages and comparison tables change language without resetting the collection, fitted topics, word clouds or generated results. Source documents, word-cloud keywords, English summaries, prompts, JSON keys and technical logs remain unchanged. Notebook setup cells are in English.

During **Fit topics**, progress reports completed documents, TF-IDF vectorization, actual LDA iterations, and word-cloud rendering. Summarization reports embedding, retrieval, and generation stages. Changing **Top r** keeps the fitted topics; changing **Topics K** or loading a new collection requires fitting again.

Google Drive is not required. Dependencies, tokenizers, and model weights are downloaded during setup. Model weights are cached in the Colab runtime and must be downloaded again when the runtime is replaced.

### Execution profiles

| Setting | `light` (default) | `paper` |
|---|---|---|
| Generation model | Qwen2.5 3B | gpt-oss-120b |
| Ollama model | `qwen2.5:3b` | `gpt-oss:120b` |
| Embedding model | Qwen3-Embedding-0.6B | Qwen3-Embedding-0.6B |
| Generation context | 16,384 tokens | 131,072 tokens |
| Number of topics (K) | Dataset-dependent (4/8/16) | Dataset-dependent (4/8/16) |
| Default retrieval depth (r) | 2 | 10 |
| GPU | GPU runtime with sufficient memory | Single NVIDIA A100-SXM4-80GB |

The `light` profile is intended for demonstration. The `paper` profile uses the recorded model identities and principal settings of the paper's benchmark; it checks the Ollama version and model digests. It is an interactive demonstration, not the full five-run benchmark.

### Public dataset: CNN/DailyMail

| Collection | Articles | Default K | Use |
|---|---:|---:|---|
| Synthetic sample | 20 | 4 | Smoke test |
| CNN/DailyMail Small | 100 | 4 | Short demo |
| CNN/DailyMail Standard (preselected) | 1,000 | 8 | Standard demo |
| CNN/DailyMail Large | 5,000 | 16 | Large collection |
| CNN/DailyMail Full | 11,490 | 16 | Full test split used in the paper |
| User upload | User-defined | Adjustable | Custom collection |

**Source and preparation.** [CNN/DailyMail 3.0.0](https://huggingface.co/datasets/abisee/cnn_dailymail), `abisee/cnn_dailymail`, `test` split, file `3.0.0/test-00000-of-00001.parquet`. See [See, Liu and Manning (2017)](https://aclanthology.org/P17-1099/) and the [upstream repository](https://github.com/abisee/cnn-dailymail). The notebook resolves the requested Hub revision (default `main`) to a commit SHA and downloads the test Parquet into the runtime-local cache. Only `article` and `id` are read. The version 3.0.0 article strings are used unchanged: no additional translation, cleaning, shortening, deduplication, or anonymization. Highlights are not used. Subsets are uniformly sampled without replacement using NumPy `Generator(PCG64(seed))` (default seed 100), then sorted by original row index. The full split is kept in original order without sampling. No dataset rows are skipped silently; unexpected split size or invalid selected rows causes an error.

**Reproducibility.** JSON records the source URL, dataset config/split, resolved commit SHA, sampling seed, NumPy version, ordered row indices, article IDs and SHA-256 of the ordered original texts (UTF-8 compact JSON array, non-ASCII preserved). Set **Revision** to a recorded commit SHA and reuse the sampling seed to reload that selection; check the IDs and hash. Changing the selection does not replace the loaded collection until **Load dataset** succeeds. The initial selection does not trigger an automatic download. The complete test Parquet is acquired even for a subset; it is cached within the current runtime.

**Rights and limitations.** The Hugging Face card lists Apache-2.0 and specifically describes the Apache-2.0 release of version 1.0.0. This does not establish unrestricted reuse rights for the underlying 3.0.0 news text. Consult the upstream terms and original publishers' rights. The repository does not distribute the external articles or highlights and does not relicense them under TopicScope's license. Public news can contain personal information; use the data responsibly. Large runs, particularly Hierarchical, may take substantial time. `light` is suitable for initial tests but may exceed context or generation limits; reduce K/r for RAG, choose a smaller collection, or use `paper`. No silent truncation is used. Partial outputs from completed methods remain visible if another method fails.

### Built-in sample: origin and preparation

The built-in sample (`SAMPLE` in `TopicScope.ipynb`) consists of **20 synthetic English documents (195 whitespace-delimited words in total)**, each a single short sentence in a news-like style. It was created specifically for TopicScope with ChatGPT assistance during development in December 2026. The exact original generation prompt, model/version, and generation settings were not archived. There is no external source publication or URL for these sentences. They are illustrative scenarios, not reports of verified real events. They are not drawn from CNN/DailyMail, PIO-NET, or other real consultation records.

| Illustrative subject | Documents |
|---|---:|
| Education and libraries | 3 |
| Healthcare | 3 |
| Transport | 3 |
| Consumer issues | 3 |
| Environment | 3 |
| Sports | 3 |
| Local government and community services | 2 |
| **Total** | **20** |

These subject groupings describe the examples' content; they are not ground-truth topic labels supplied to LDA. The sample has no reference summaries or train/test split.

**Preparation and modifications.** The sample was composed as short standalone English sentences. No external text extraction, translation, anonymization, summarization, or dataset sampling was involved in the recorded preparation. The same 20 sentences and their order are retained from the initial self-contained notebook through the current UI version. For distribution, an exact UTF-8, one-document-per-line copy (LF line endings, final newline) is provided at [data/sample_synthetic_en.txt](data/sample_synthetic_en.txt). The notebook embeds the same text and does not need to download this file.

**Processing at execution time.** For topic modeling, spaCy extracts noun/proper-noun lemmas, lowercases them, and constructs unigram TF-IDF features (up to 1,000) before fitting LDA (up to 30 iterations). This representation is used to extract topics; the stored original sentences are not rewritten. RAG embeds the original documents without truncation, retrieves documents for each topic, and generates intermediate summaries from the selected original text. Hierarchical summarization also uses the original document text. These are analytical processing steps, not modifications to the distributed sample.

**Purpose and limitations.** The sample is only for checking the user interface, topic extraction, retrieval, and summarization workflow. Its small size and intentionally varied subjects do not establish summary accuracy, statistical performance, or generalization. The repository's CC BY-NC-SA 4.0 license applies to the distributed sample to the extent that the licensor holds applicable rights.

Sample identifier: `topicscope-synthetic-en-20`  
SHA-256 of the distributed UTF-8 text file: `e2cca7c359f77985d22c9d32d06ff44c16968820f410f9fa0e5b43eec0ebb672`

### Input documents

The built-in sample requires no upload; select it and click **Load dataset**. To analyze your own documents, choose a UTF-8 TXT or JSONL file, select the corresponding **Format**, and click **Load file**.

**TXT: one article per line**

```text
The city library opened a new reading room.
The railway operator added weekend trains.
A consumer association published guidance on online shopping returns.
```

For multiline articles, select **Documents separated by -----** and place a line containing `-----` between documents.

**JSONL:** one JSON object per line, with an `article` or `text` field.

```jsonl
{"article":"The city library opened a new reading room."}
{"article":"The railway operator added weekend trains."}
```

## Summarization methods

TopicScope provides the four strategies evaluated in the revised IKE 2026 study.

| Method | Description |
|---|---|
| Topic-Based (TB) | Generates a collection-level summary directly from LDA-derived keyword–weight pairs. |
| Topic-Based RAG (TB-RAG) | Retrieves original articles for each topic, summarizes them, and integrates the intermediate summaries together with the topic representations. |
| Topic-Driven RAG (TD-RAG) | Uses the same topic-guided retrieval and intermediate summarization, but supplies only the intermediate summaries at final integration. |
| Hierarchical (H) | Recursively summarizes all documents in batches without topic-guided retrieval. |

Here, K is the number of LDA topics and r is the number of articles retrieved per topic. The comparison displays setup-plus-online time, online time, speedup against H (once H completes), keyword coverage, generation calls and summary length. A separate workload table displays unique original articles passed to generation (by source row), article selections (including overlap across RAG topics), completed generation calls, attempts and model-reported input/output tokens including recorded retries. TB has zero original articles passed to generation (LDA still sees the full corpus); H uses every original article in its first level. Token counts exclude embeddings and output counts may include reasoning; missing counts are shown as unavailable, with partial totals retained in JSON. Speedup is H setup-plus-online time divided by the method's corresponding time. Reused setup time is attributed to applicable methods. Dataset download and UI rendering are excluded. Keyword coverage measures representative topic words, not factual accuracy; no ROUGE/BERTScore is computed in the demo.

## Research and evaluation

Hiroki Tanioka. *A Feasibility Study of Topic-Guided Local LLM Summarization for Privacy-Sensitive Document Collections*. Revised selected-paper manuscript, IKE 2026 (CSCE 2026).

The revised study evaluates the four strategies on the full [CNN/DailyMail dataset, version 3.0.0](https://huggingface.co/datasets/abisee/cnn_dailymail) test split (11,490 articles; see See, Liu, and Manning, 2017, [ACL paper](https://aclanthology.org/P17-1099/)). This external benchmark is separate from the built-in synthetic sample. Its articles and highlights are not distributed with this notebook. The [evaluation records](results/) include the numeric results of 20 main runs (five matched replications of four methods) and 40 final-integration ablation conditions. See [results/README.md](results/README.md) for details.

The interactive notebook does not include the full benchmark harness, reference summaries, or bundled source articles. It reports demonstration measurements, which are distinct from the paper's active-stage timing and reference-based evaluation. The built-in sample is synthetic and is not part of the benchmark.

## Tests

CPU unit tests use a mock inference backend to check the summarization pipeline. They do not validate GPU inference or summary quality.

```bash
python -m pip install numpy scikit-learn pandas ipython ipywidgets matplotlib wordcloud
python -m unittest discover -s tests -v
```

## Privacy and limitations

Google Colab is a hosted environment. Use public or synthetic documents for this demonstration; do not upload confidential or personal information. Local inference within Colab does not constitute an on-premises privacy deployment. Generated summaries may contain omissions or factual errors and should be reviewed before use. GPU and widget behavior may depend on the runtime configuration.

## License

TopicScope is publicly available research software licensed under the [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0)](LICENSE).

A patent application has been filed in relation to part of the research outcomes associated with this software. Patent and trademark rights are not granted under this license. Commercial uses requiring copyright permission must be separately authorized by the relevant rights holders.

Third-party libraries, models, and datasets are subject to their respective licenses and terms of use.

## Author

[Hiroki Tanioka](https://taniokah.github.io/index.en.html)
