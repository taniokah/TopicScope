# Evaluation records

[日本語 (JA)](README_ja.md) · [TopicScope](../README.md)

This directory contains the numerical evaluation records from the corrected benchmark reported in Hiroki Tanioka, *A Feasibility Study of Topic-Guided Local LLM Summarization for Privacy-Sensitive Document Collections* (IKE 2026, revised selected-paper manuscript).

The records are from the full [CNN/DailyMail 3.0.0 test split](https://huggingface.co/datasets/abisee/cnn_dailymail) (11,490 articles treated as one collection), evaluated using five matched runs on NVIDIA A100-SXM4-80GB GPUs. The generation model is `gpt-oss:120b`. Reference summaries are silver references derived from human-written article highlights through hierarchical summarization, with the historical intermediate-reference repair described in the manuscript. These files contain benchmark results, not measurements produced by the interactive TopicScope notebook.

## Files

| File | Records | Description |
| --- | ---: | --- |
| [`runs_with_windowed_bert.csv`](runs_with_windowed_bert.csv) | 20 | Five matched runs of four summarization methods (TB, TB-RAG, TD-RAG and H). |
| [`grounded_ablation.csv`](grounded_ablation.csv) | 40 | Five runs, two intermediate-summary banks, two topic-block conditions and two requested output-length units. |

## Main benchmark

In `runs_with_windowed_bert.csv`, `run` identifies a matched run (1–5). The generation seed is `100 + run`; the LDA random state is fixed at 100.

| `method` value | Abbreviation | Description |
| --- | --- | --- |
| `Topic-Based` | TB | Final generation from topic representations alone. |
| `Topic-Based-RAG` | TB-RAG | Topic-guided retrieval; final integration of topic representations and intermediate summaries. |
| `Topic-Driven-RAG` | TD-RAG | The same retrieval and intermediate procedure; final integration of intermediate summaries without an explicit topic block. |
| `Hierarchical` | H | Exhaustive recursive batch summarization. |

### Selected columns

| Column | Meaning |
| --- | --- |
| `active_setup_plus_online_s` | Sum of applicable setup and online stage times, in seconds. |
| `active_online_s` | Sum of online stage times, in seconds. |
| `continuous_online_wall_s` | Continuous online wall-clock duration; may be blank for interrupted runs. A blank is not zero. |
| `spacy_s`, `lda_s`, `index_s`, `online_retrieval_s`, `llm_s` | Measured stage times, in seconds. |
| `llm_calls`, `llm_attempts`, `retry_s` | Completed generation calls, recorded attempts (including retries), and time of unsuccessful recorded attempts (seconds). |
| `prompt_tokens`, `generated_tokens` | Model-reported generation-stage input and output token counts, including recorded unsuccessful attempts; embedding tokens are excluded. Generated tokens may include reasoning tokens. |
| `words`, `characters` | Observed final summary length; the word count uses whitespace separation. |
| `rouge1`, `rouge2`, `rougeL`, `rougeLsum` | Stemmed ROUGE F1 scores. |
| `bertscore_standard_f1` | Standard BERTScore F1, subject to the encoder context limit. |
| `windowed_bertscore_f1` | Separate windowed BERTScore F1, with independent block encoding and matching across all blocks. Not interchangeable with standard BERTScore. |
| `topic_keyword_coverage` | Fraction of representative topic-keyword slots found in the summary. |
| `coverage_js` | One minus the base-2 Jensen–Shannon distance between the inferred topic distributions of the generated summary and its silver reference. Not a direct measure of original-corpus coverage. |
| `reference_kind` | Identifier of the silver-reference construction (`Phase3-Silver-repair`). |

Setup costs are attributed to each applicable method. Active-stage timings exclude acquisition, evaluation, and idle time outside measured stages; they are not uninterrupted end-to-end wall-clock latencies. For the complete measurement protocol, refer to the manuscript.

## Final-integration ablation

| Column | Meaning |
| --- | --- |
| `run` | Matched run (1–5). |
| `bank` | Intermediate-summary bank from TB-RAG (`TB`) or TD-RAG (`TD`); these labels do not denote the topic-only TB method. |
| `k` | Explicit topic block at final integration: `0` absent, `1` present. This is a binary indicator, not the number of topics. |
| `unit` | Requested output target of approximately 1,000 `characters` or 1,000 `words`. |
| `reused_main_final` | `True` if the main benchmark output was reused; `False` for an additional generation. |
| `final_integration_s` | Final integration time, in seconds. |
| `words` | Observed summary length in whitespace-delimited words. |
| `rouge1`, `rouge2`, `rougeL`, `rougeLsum` | ROUGE F1 scores. |

Ten rows reuse main outputs and 30 are additional generations. The two intermediate banks have identical content within each run. For factorial analysis, average the two bank scores within each run and condition before calculating contrasts; the effective replication count is **five**, not 40. Likewise, main-method comparisons should be paired by `run`. All five runs use one fixed collection, not five independent document collections.

The output-length instruction is a soft target, not a strictly enforced budget. Reference-based scores measure agreement with silver references, not source-level factual accuracy. The ablation examines the effect of reintroducing topics at final integration, not the effect of removing topic-guided retrieval.

## Data and licensing

These CSV files contain numerical records only; source articles, generated summaries, intermediate-bank hashes, session identifiers and confidential consumer consultation records are not distributed here. The CNN/DailyMail dataset is available from its provider and remains subject to its applicable terms. See the [repository license](../LICENSE) for the rights that can be granted over the repository materials and the [main README](../README.md) for third-party and patent-related notices.
