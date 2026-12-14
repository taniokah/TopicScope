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

改訂論文ではCNN/DailyMailのテストセット全11,490記事を用いて4手法を評価しています。[評価データ](results/) には主実験20件（4手法×5回）と最終統合の要因分析40条件の数値結果を収録しています。詳細は [results/README.md](results/README.md) を参照してください。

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
