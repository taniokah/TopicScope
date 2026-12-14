# TopicScope

**Topic-guided document collection summarization with local LLMs**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/taniokah/TopicScope/blob/main/TopicScope.ipynb)

[日本語](README_ja.md)

## Overview

TopicScope is an interactive research tool for exploring and summarizing large collections of English documents. It combines topic modeling, retrieval-augmented generation (RAG), and locally executable large language models (LLMs). Its goal is to reduce the generation workload while retaining useful information from the original documents.

The notebook supports LDA topic visualization with word clouds, four summarization methods, comparison of processing times and topic keyword coverage, and export of generated summaries and measurements as JSON. Inference runs through Ollama within the Colab runtime, without an external LLM inference API or API key.

## Quick start

1. Click **Open in Colab** above.
2. Select a GPU runtime in **Runtime > Change runtime type**.
3. Select the `light` profile in the first code cell and run all cells in order.
4. Use the 20 built-in synthetic English documents (loaded by default), or upload your own documents.
5. Set **Topics K** and **Top r**, then click **Fit topics** to visualize the topics.
6. Select a summarization method, or **All four methods**, and click **Run summary**. The word clouds remain visible; the comparison table updates as each method finishes. Select a completed method in **View summary** to read its full output.
7. Click **Export JSON** to download the results.

During **Fit topics**, progress reports completed documents, TF-IDF vectorization, actual LDA iterations, and word-cloud rendering. Summarization reports embedding, retrieval, and generation stages. Changing **Top r** keeps the fitted topics; changing **Topics K** or loading a new collection requires fitting again.

Google Drive is not required. Dependencies, tokenizers, and model weights are downloaded during setup. Model weights are cached in the Colab runtime and must be downloaded again when the runtime is replaced.

### Execution profiles

| Setting | `light` (default) | `paper` |
|---|---|---|
| Generation model | Qwen2.5 3B | gpt-oss-120b |
| Ollama model | `qwen2.5:3b` | `gpt-oss:120b` |
| Embedding model | Qwen3-Embedding-0.6B | Qwen3-Embedding-0.6B |
| Generation context | 16,384 tokens | 131,072 tokens |
| Default number of topics (K) | 4 | 16 |
| Default retrieval depth (r) | 2 | 10 |
| GPU | GPU runtime with sufficient memory | Single NVIDIA A100-SXM4-80GB |

The `light` profile is intended for demonstration. The `paper` profile uses the recorded model identities and principal settings of the paper's benchmark; it checks the Ollama version and model digests. It is an interactive demonstration, not the full five-run benchmark.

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

The built-in sample requires no upload. To analyze your own documents, choose a UTF-8 TXT or JSONL file, select the corresponding **Format**, and click **Load file**.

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

Here, K is the number of LDA topics and r is the number of articles retrieved per topic. The final summaries and measured processing times are displayed for comparison. Keyword coverage measures the presence of representative topic words, not factual accuracy.

## Research and evaluation

Hiroki Tanioka. *A Feasibility Study of Topic-Guided Local LLM Summarization for Privacy-Sensitive Document Collections*. Revised selected-paper manuscript, IKE 2026 (CSCE 2026).

The revised study evaluates the four strategies on the full [CNN/DailyMail dataset, version 3.0.0](https://huggingface.co/datasets/abisee/cnn_dailymail) test split (11,490 articles; see See, Liu, and Manning, 2017, [ACL paper](https://aclanthology.org/P17-1099/)). This external benchmark is separate from the built-in synthetic sample. Its articles and highlights are not distributed with this notebook. The [evaluation records](results/) include the numeric results of 20 main runs (five matched replications of four methods) and 40 final-integration ablation conditions. See [results/README.md](results/README.md) for details.

The interactive notebook does not include the full benchmark harness, reference summaries, or source articles. It reports demonstration measurements, which are distinct from the paper's active-stage timing and reference-based evaluation. The built-in sample is synthetic and is not part of the benchmark.

## Tests

CPU unit tests use a mock inference backend to check the summarization pipeline. They do not validate GPU inference or summary quality.

```bash
python -m pip install numpy scikit-learn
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
