# Evaluation records / 評価データ

These are numeric records from the completed corrected IKE 2026 benchmark, not results produced by the interactive notebook. Source text, generated summaries, session identifiers and intermediate-bank hashes are not included.

- `runs_with_windowed_bert.csv`: 20 rows (5 runs × 4 methods). `active_setup_plus_online_s` and `active_online_s` are measured stage-time sums in seconds. `continuous_online_wall_s` can be blank when a run was interrupted. `rouge*` columns are F1 scores; standard and windowed BERTScore are distinct metrics. `coverage_js` is 1 minus the base-2 Jensen–Shannon distance.
- `grounded_ablation.csv`: 40 rows (5 runs × 2 intermediate banks × 2 topic-block conditions × 2 length units). `k=1` means the topic block is present at final integration. `unit` is the requested length unit. The banks have identical content within a run; use five run-level replications, not 40 independent samples. Ten rows reuse main outputs.

数値データは論文の修正済み比較実験の記録です。デモの処理時間とは測定範囲が異なります。元記事、生成要約、非公開相談データは含まれません。
