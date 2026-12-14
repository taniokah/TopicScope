# TopicScope

**ローカルLLMを用いたトピック誘導型文書集合要約**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/taniokah/TopicScope/blob/main/TopicScope.ipynb)

[English](README.md)

## 概要

TopicScopeは、大規模な英文文書集合の分析・要約を行う対話型の研究用ツールです。トピックモデル、検索拡張生成（RAG）、ローカル実行可能な大規模言語モデル（LLM）を組み合わせ、原文の有用な情報を活用しながらLLMの生成処理負荷を削減することを目的としています。

LDAによるトピック抽出、Word Cloudによる可視化、4種類の要約手法、処理時間とトピックキーワードカバレッジの比較、JSON形式での結果保存に対応しています。Colabランタイム内のOllamaで推論を実行するため、外部LLM推論APIやAPIキーは不要です。

## 利用方法

1. 上部の **Open In Colab** をクリックします。
2. 「ランタイム」→「ランタイムのタイプを変更」でGPUを選択します。
3. 最初のコードセルで `light` を選択し、すべてのセルを順番に実行します。
4. 内蔵サンプル文書20件（初期状態で読み込み済み）または独自の文書を使用します。
5. **Topics K** と **Top r** を設定し、**Fit topics** をクリックしてトピックを可視化します。
6. 要約手法または **All four methods** を選択し、**Run summary** をクリックします。
7. **Export JSON** で結果をダウンロードします。

Google Driveは不要です。初回セットアップ時に依存ライブラリ、トークナイザー、モデルを取得します。モデルはColabランタイム内に保存され、ランタイムが新しくなると再取得が必要です。

**進捗表示と結果の確認：** Fit topicsでは前処理済み文書数、TF-IDF、LDAの実際の反復回数、Word Cloud描画の進捗を表示します。要約実行後もWord Cloudを保持し、4手法の比較表を順次更新します。View summaryで全文を切り替えられます。Top rの変更ではトピックを保持し、Topics Kの変更・新規文書の読み込み時には再学習が必要です。

### 実行プロファイル

| 設定 | `light`（既定） | `paper` |
|---|---|---|
| 生成モデル | Qwen2.5 3B | gpt-oss-120b |
| Ollamaモデル | `qwen2.5:3b` | `gpt-oss:120b` |
| 埋め込みモデル | Qwen3-Embedding-0.6B | Qwen3-Embedding-0.6B |
| 生成コンテキスト長 | 16,384トークン | 131,072トークン |
| 初期トピック数（K） | 4 | 16 |
| 初期検索件数（r） | 2 | 10 |
| GPU | 十分なメモリを持つGPU | NVIDIA A100-SXM4-80GB 1基 |

`light` は簡易デモ用です。`paper` は論文の実験で使用したモデル識別子と主要設定を用い、Ollamaのバージョンおよびモデルのダイジェストを検証します。ただし、論文の全5回の比較実験を再現するベンチマーク環境ではありません。

### 内蔵サンプルの出典・作成方法・加工内容

内蔵サンプル（`TopicScope.ipynb` の `SAMPLE`）は、**英文の人工文書20件（空白区切りで合計195語）**です。1件はニュース記事風の短い1文で構成されています。2026年12月のTopicScope開発時に、ChatGPTの支援を受けてデモ専用に作成しました。当初の生成プロンプト、モデル名・バージョン、生成設定は保存されていません。これらの文に対応する外部の掲載元・出典URLはありません。実在する出来事を確認した報道ではなく、説明用の架空の事例です。CNN/DailyMail、PIO-NET、その他の実際の相談記録から抽出した文書ではありません。

| 内容の分類 | 文書数 |
|---|---:|
| 教育・図書館 | 3 |
| 医療・健康 | 3 |
| 交通 | 3 |
| 消費者問題 | 3 |
| 環境 | 3 |
| スポーツ | 3 |
| 地方行政・地域サービス | 2 |
| **合計** | **20** |

この分類は文書の内容を説明するためのものであり、LDAに与える正解トピックラベルではありません。正解要約や学習・テスト分割はありません。

**作成・加工内容：** 独立した短い英文を人工的に作成しました。記録されている作成過程では、外部文書の抽出、翻訳、匿名化、要約、データセットからのサンプリングは行っていません。自己完結型Notebookの初版から現在のUI版まで20件の本文・並び順を維持しています。配布用として、同一内容をUTF-8の1行1文書形式（LF改行、末尾改行あり）にした [data/sample_synthetic_en.txt](data/sample_synthetic_en.txt) を掲載しています。Notebookには同じ文書が内蔵されているため、このファイルのダウンロードは実行に必要ありません。

**実行時の前処理：** トピック抽出では、spaCyで名詞・固有名詞の原形を抽出して小文字化し、単語単位のTF-IDF特徴量（最大1,000次元）を構築した後、LDA（最大30反復）を適用します。この処理はトピック抽出用の表現を作るもので、保存された原文を書き換えるものではありません。RAGでは原文を切り詰めずに埋め込み、トピックごとに検索した原文から中間要約を生成します。階層型要約でも原文を使用します。これらは実行時の分析処理であり、配布サンプル自体の加工とは区別します。

**用途と制約：** UI、トピック抽出、検索、要約処理の動作確認を目的としています。文書数が少なく、話題を意図的に分散させているため、要約精度や統計的性能、他の文書集合への汎化性能を評価するデータセットではありません。配布サンプルには、ライセンサーが有する権利の範囲で本リポジトリのCC BY-NC-SA 4.0を適用します。

サンプル識別子：`topicscope-synthetic-en-20`  
配布用UTF-8テキストのSHA-256：`e2cca7c359f77985d22c9d32d06ff44c16968820f410f9fa0e5b43eec0ebb672`

### 入力文書

内蔵サンプルで試す場合は、文書の準備は不要です。独自の文書を使用する場合は、UTF-8のTXTまたはJSONLファイルを選択し、**Format** を指定して **Load file** をクリックします。

**TXT：1行1文書**

```text
The city library opened a new reading room.
The railway operator added weekend trains.
A consumer association published guidance on online shopping returns.
```

複数行の文書を扱う場合は、文書の間に `-----` だけの行を置き、**Documents separated by -----** を選択してください。

**JSONL：** 1行につき1つのJSONオブジェクトを記述します。`article` または `text` フィールドに本文を格納します。

```jsonl
{"article":"The city library opened a new reading room."}
{"article":"The railway operator added weekend trains."}
```

## 要約手法

IKE 2026の改訂論文で評価した4つの手法を利用できます。

| 手法 | 概要 |
|---|---|
| Topic-Based (TB) | LDAのキーワードと重みから文書集合全体の要約を直接生成します。 |
| Topic-Based RAG (TB-RAG) | トピックごとに原文を検索・中間要約し、トピック表現と中間要約を最終統合します。 |
| Topic-Driven RAG (TD-RAG) | 同じ検索と中間要約を行いますが、最終統合には中間要約のみを明示的に入力します。 |
| Hierarchical (H) | トピック検索を用いず、全文書をバッチ分割して再帰的に要約します。 |

KはLDAのトピック数、rは各トピックの検索記事数です。生成要約と処理時間などを比較できます。キーワードカバレッジは代表語の出現を測る指標であり、事実の正確性を表すものではありません。

## 研究成果・評価データ

Hiroki Tanioka. *A Feasibility Study of Topic-Guided Local LLM Summarization for Privacy-Sensitive Document Collections*. IKE 2026（CSCE 2026）改訂選抜論文原稿。

改訂論文では [CNN/DailyMail データセット version 3.0.0](https://huggingface.co/datasets/abisee/cnn_dailymail) のテストセット全11,490記事を用いて4手法を評価しています（See, Liu, and Manning, 2017, [ACL論文](https://aclanthology.org/P17-1099/)）。この外部評価用データセットは内蔵人工サンプルとは別のものであり、元記事やハイライトはNotebookに同梱していません。[評価データ](results/) には主実験20件（4手法×5回）と最終統合の要因分析40条件の数値結果を収録しています。詳細は [results/README.md](results/README.md) を参照してください。

対話型Notebookには、全ベンチマークの実行環境、参照要約、元記事は含まれていません。デモの処理時間や評価は論文の計測・参照要約に基づく評価とは異なります。内蔵サンプルは人工的に作成した文書であり、論文の評価データセットではありません。

## テスト

CPU単体テストでは模擬推論を使用して要約処理を検証します。GPU推論や要約品質の検証ではありません。

```bash
python -m pip install numpy scikit-learn
python -m unittest discover -s tests -v
```

## プライバシーと注意事項

Google Colabはホスト型環境です。このデモでは公開文書または人工文書を使用し、機密情報や個人情報はアップロードしないでください。Colab内でのローカル推論はオンプレミス環境での機密情報処理と同等ではありません。生成要約には情報の欠落や誤りが含まれる可能性があるため、利用前に内容を確認してください。GPUやUIの動作はランタイム環境に依存する場合があります。

## ライセンス

TopicScopeは、[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International（CC BY-NC-SA 4.0）](LICENSE) の下で公開する研究用ソフトウェアです。

本ソフトウェアに関連する研究成果の一部について特許出願が行われています。本ライセンスには特許権および商標権の利用許諾は含まれません。著作権上の許諾を必要とする商用利用には、該当する権利者から別途許諾を得る必要があります。

外部ライブラリ、言語モデル、データセットについては、それぞれのライセンスおよび利用条件に従ってください。

## 著者

[谷岡 広樹（Hiroki Tanioka）](https://taniokah.github.io/index.en.html)
