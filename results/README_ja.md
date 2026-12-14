# 評価データ

[English (EN)](README.md) · [TopicScope](../README_ja.md)

本ディレクトリには、谷岡広樹 *A Feasibility Study of Topic-Guided Local LLM Summarization for Privacy-Sensitive Document Collections*（IKE 2026、Selected Paper改訂原稿）で報告した、修正済み比較実験の数値データを収録しています。

評価には [CNN/DailyMail 3.0.0のtest split全体](https://huggingface.co/datasets/abisee/cnn_dailymail)（11,490記事を一つの文書集合として扱う）を使用し、NVIDIA A100-SXM4-80GB GPU上で対応のある5回の実験を行いました。生成モデルは `gpt-oss:120b` です。参照要約には、人手で作成された記事ごとのハイライトを階層的に要約したSilver Referenceを使用しています。過去の中間参照要約の修復方法は論文に記載しています。ここに収録するのは論文の実験結果であり、対話型TopicScope Notebookの実行時に得られる測定値ではありません。

## ファイル一覧

| ファイル | レコード数 | 内容 |
| --- | ---: | --- |
| [`runs_with_windowed_bert.csv`](runs_with_windowed_bert.csv) | 20 | 4手法（TB、TB-RAG、TD-RAG、H）×対応のある5回の比較実験。 |
| [`grounded_ablation.csv`](grounded_ablation.csv) | 40 | 5回×中間要約バンク2種類×トピックブロックの有無×出力長の指定単位2種類。 |

## 主比較実験

`runs_with_windowed_bert.csv` の `run` は対応する実験番号（1～5）です。生成時の乱数シードは `100 + run`、LDAの乱数シードは100に固定しています。

| `method` の値 | 略称 | 内容 |
| --- | --- | --- |
| `Topic-Based` | TB | トピック表現のみを入力として最終要約を生成。 |
| `Topic-Based-RAG` | TB-RAG | トピック駆動の検索を行い、トピック表現と中間要約を最終統合。 |
| `Topic-Driven-RAG` | TD-RAG | 同じ検索・中間要約処理を行い、明示的なトピックブロックを再入力せず中間要約のみを最終統合。 |
| `Hierarchical` | H | 全文書を対象とした再帰的な階層型バッチ要約。 |

### 主な列の説明

| 列名 | 内容 |
| --- | --- |
| `active_setup_plus_online_s` | 該当する前処理・準備段階とオンライン処理の計測時間の合計（秒）。 |
| `active_online_s` | オンライン処理の各計測段階の時間の合計（秒）。 |
| `continuous_online_wall_s` | 中断のないオンライン処理の実経過時間。中断した実験では空欄の場合があります。空欄は0を意味しません。 |
| `spacy_s`, `lda_s`, `index_s`, `online_retrieval_s`, `llm_s` | 各処理段階の計測時間（秒）。 |
| `llm_calls`, `llm_attempts`, `retry_s` | 完了した生成呼び出し数、再試行を含む記録済み試行数、記録済み失敗試行の時間（秒）。 |
| `prompt_tokens`, `generated_tokens` | 失敗試行を含む生成処理のモデル報告入出力トークン数。Embedding処理のトークンは対象外。生成トークンには推論用トークンを含む場合があります。 |
| `words`, `characters` | 実際の最終要約の語数・文字数。語数は空白区切りで計数。 |
| `rouge1`, `rouge2`, `rougeL`, `rougeLsum` | 語幹処理を用いたROUGEのF1スコア。 |
| `bertscore_standard_f1` | エンコーダのコンテキスト長制限を受ける標準BERTScore F1。 |
| `windowed_bertscore_f1` | ブロックごとに独立して符号化し、全ブロック間でマッチングする別方式のBERTScore F1。標準BERTScoreとは区別。 |
| `topic_keyword_coverage` | トピック代表語の各スロットのうち、要約に含まれるものの割合。 |
| `coverage_js` | 生成要約とSilver Referenceの推定トピック分布間のJensen–Shannon距離（底2）を1から引いた値。原文集合の網羅率を直接測る指標ではありません。 |
| `reference_kind` | Silver Referenceの作成方法の識別子（`Phase3-Silver-repair`）。 |

準備処理の時間は、それを必要とする各手法に帰属させています。計測対象外のデータ・モデル取得、評価、待機時間などは含みません。処理時間は各段階の計測値の合計であり、中断のないエンドツーエンドの実経過時間とは異なります。測定条件の詳細は論文を参照してください。

## 最終統合の要因分析（Ablation Study）

| 列名 | 内容 |
| --- | --- |
| `run` | 対応する実験番号（1～5）。 |
| `bank` | TB-RAG由来（`TB`）またはTD-RAG由来（`TD`）の中間要約バンク。ここでの`TB`はトピックのみを入力とする手法TBを意味しません。 |
| `k` | 最終統合時の明示的なトピックブロックの有無。`0`はなし、`1`はあり。トピック数ではなく二値の指示変数です。 |
| `unit` | 約1,000文字（`characters`）または約1,000語（`words`）の出力長指定。 |
| `reused_main_final` | `True`は主比較実験の出力を再利用、`False`は追加生成。 |
| `final_integration_s` | 最終統合処理の時間（秒）。 |
| `words` | 実際の要約語数（空白区切り）。 |
| `rouge1`, `rouge2`, `rougeL`, `rougeLsum` | ROUGEのF1スコア。 |

40レコードのうち10件は主比較実験の出力を再利用し、30件は追加生成したものです。各実験内の2種類の中間要約バンクは同一内容です。要因効果を推定する際は、各実験・各条件内で2バンクのスコアを平均してから対比を計算してください。有効な反復数は40ではなく**5**です。主比較実験の手法間比較も `run` で対応付けます。5回の実験は同一の文書集合に対する反復であり、独立した5つの文書集合に対する実験ではありません。

出力長は厳密に強制された長さではなく、プロンプト上の目標値です。参照要約に基づく評価値はSilver Referenceとの一致度を表すものであり、原文に対する事実正確性を保証するものではありません。本要因分析が検証するのは最終統合時にトピック情報を再入力する効果であり、トピック駆動検索そのものを除去する効果ではありません。

## データとライセンス

CSVには数値データのみを収録しており、元記事、生成要約、中間要約バンクのハッシュ、セッション識別子、非公開の消費者相談記録は配布していません。CNN/DailyMailは提供元から取得し、適用される利用条件に従ってください。本リポジトリの資料について許諾可能な権利の範囲は [LICENSE](../LICENSE)、第三者の権利や特許に関する説明は [メインREADME](../README_ja.md) を参照してください。
