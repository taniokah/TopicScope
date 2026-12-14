# TopicScope

ローカル実行可能なLLMを用いた大規模文書集合の対話型要約システムです。

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/taniokah/TopicScope/blob/main/TopicScope.ipynb) · [English](README.md)

## 利用方法

改訂版ではNotebook内にプログラムを収録しています。Google Driveのマウント、ZIPの取得、著者名による認証は不要です。モデルはColabランタイム内の `/content/topicscope_models` にのみ保存します。ランタイムを削除するとモデルも消えるため、新しいランタイムでは再取得が必要です。文書はブラウザからアップロードし、結果はブラウザでダウンロードします。依存ライブラリ・モデル・トークナイザーの取得にはインターネット接続が必要です。

1. ColabでNotebookを開き、GPUランタイムを選択します。
2. 最初のセルで `light` または `paper` を指定し、4つのコードセルを順番に実行します。
3. サンプルデータ、またはUTF-8のTXT・JSONLファイルを使用します。TXTは従来の1行1文書形式、または `-----` の行で文書を区切る形式に対応します。JSONLは `article` または `text` フィールドを使用します。
4. トピック数Kと検索件数rを指定し、Fit topicsでトピック抽出とWord Cloud表示を行います。
5. 手法を選択してRun summaryを実行します。Export JSONで結果を保存できます。

| モード | 生成モデル | GPU | 初期K / r |
|---|---|---|---|
| light（既定） | qwen2.5:3b | GPU（軽量構成） | 4 / 2 |
| paper | gpt-oss:120b | A100-SXM4-80GB 1基 | 16 / 10 |

両モードでQwen3-Embedding-0.6Bを使用します。paperは論文と同じモデル識別子・主要設定を使うデモであり、5回の評価実験そのものではありません。モデルのダイジェストとOllama 0.40.21を検証し、不一致の場合は停止します。GPUでの実動作やColabのUIは別途確認が必要です。

## 要約手法

- Topic-Based：LDAトピック表現QのみをLLMに入力する方式。
- Topic-Based RAG：トピックごとの検索記事を中間要約し、最終統合にQと中間要約の両方を使用する方式。
- Topic-Driven RAG：同じ検索と中間要約を行い、最終統合には中間要約だけを明示的に入力する方式。
- Hierarchical：全文書をバッチ分割して再帰的に要約する方式。

## 研究成果・再現性

Hiroki Tanioka, *A Feasibility Study of Topic-Guided Local LLM Summarization for Privacy-Sensitive Document Collections*, CSCE 2026 / IKE 2026 改訂選抜論文原稿。出版情報は確定後に更新します。

`results/` には修正済み主実験20件と要因分析40条件の数値データのみを収録しています。セッション識別子・中間要約ハッシュを除外しており、元記事・生成要約・非公開の相談データは収録していません。全ベンチマークの実行Notebookは今回の公開候補に含めていません。デモの時間は論文のactive-stage timeとは異なる測定です。

CPUテストは `python -m pip install numpy scikit-learn` の後、`python -m unittest discover -s tests -v` で実行できます。模擬推論によるアルゴリズム検証であり、GPU推論や品質の確認ではありません。

## 注意事項・ライセンス

Colabはホスト型環境です。機密文書はアップロードしないでください。生成内容は事実確認が必要です。既存のLICENSE（旧README記載のCC BY-NC-SA 4.0）を変更せずに使用する方針です。第三者モデル・ライブラリには個別の条件があります。関連研究成果の一部について特許出願済みであり、特許実施許諾を意味するものではありません。公開前に権利・公開範囲を確認してください。
