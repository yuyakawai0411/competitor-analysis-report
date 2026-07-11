# 実装計画: semiconductor-summary

## サマリー

| 実装順序 | 作成ファイル | 実装内容の概要 |
|---------|------------|--------------|
| Phase 1 | `.claude/skills/semiconductor-summary/SKILL.md` | Skillのエントリーポイント・ワークフロー定義（Step 1〜7） |
| Phase 2 | `.claude/skills/semiconductor-summary/scripts/validate.py` | 出力ファイルの自動品質チェックスクリプト |
| Phase 3 | `.claude/skills/semiconductor-summary/config/config.json` | 対象会社名・対象年月の設定ファイル |

---

## Phase 1: SKILL.md

- **作成ファイル**: `.claude/skills/semiconductor-summary/SKILL.md`
- **実装内容**:
  - Skill起動時の引数チェック（`config.json` の存在確認）
  - Step 1: `config.json` の読み込み（company・year・month の取得）
  - Step 2: 対象期間の算出（月初〜月末の日付を自動計算）
  - Step 3: インフィニオン公式HP（https://www.infineon.com/ja）からの新製品情報収集（WebFetch / WebSearch）
  - Step 4: EE Times（https://eetimes.itmedia.co.jp/）からのインフィニオン関連記事収集（WebFetch / WebSearch）
  - Step 5: 収集情報をもとにサマリー生成（情報なしフィールドは「情報なし」、収集0件は「新製品なし」ファイルを生成）
  - Step 6: `validate.py` を呼び出して自動品質チェックを実行
  - Step 7: `output/summaries/YYYY-MM_<company>.txt` への保存・エラーログの出力
- **動作検証**:
  - `/semiconductor-summary` を実行し、`output/summaries/YYYY-MM_Infineon.txt` が生成されることを確認
  - `config.json` を意図的に不正な形式にして、エラーメッセージが表示されることを確認
  - 存在しない月（例: 2020-01）を指定して「新製品なし」ファイルが生成されることを確認
- **確認事項**:
  - ワークフローのStep数（7ステップ）はこれで確定か
  - WebFetch / WebSearch で取得できない場合のスキップ後、他方のサイトから情報が取れた場合はそちらの情報だけでサマリーを生成してよいか
  - エラーログのファイルパスは `output/summaries/error.log` で問題ないか

---

## Phase 2: scripts/validate.py

- **作成ファイル**: `.claude/skills/semiconductor-summary/scripts/validate.py`
- **実装内容**:
  - 生成されたテキストファイルを受け取り、以下の品質チェックを行う:
    1. 必須フィールド（製品名・スペック概要・価格・リリース・対象マーケット・競合差分）が各エントリに存在するか
    2. 情報源URLが記載されているか
    3. 取得日が記載されているか
    4. 取得件数が0件（「新製品なし」ファイル）の場合に警告を出力する
  - チェック失敗項目はコンソールに警告として表示する
- **動作検証**:
  - 正常なサマリーファイルを渡して全チェックがパスすることを確認
  - フィールドが欠けたファイルを渡して警告が表示されることを確認
  - `python .claude/skills/semiconductor-summary/scripts/validate.py output/summaries/2026-04_Infineon.txt` で直接実行して動作確認
- **確認事項**:
  - スクリプトの実行環境はPythonで問題ないか（標準ライブラリのみ使用予定）
  - 品質チェックが失敗した場合、Skillの処理を中断するか、警告のみで続行するか

---

## Phase 3: config/config.json

- **作成ファイル**: `.claude/skills/semiconductor-summary/config/config.json`
- **実装内容**:
  - Skillの設定ファイル。以下の項目を記述する:
    ```json
    {
      "company": "Infineon",
      "year": 2026,
      "month": 4
    }
    ```
  - 定期実行時は `year`・`month` を前月に更新してから実行する
- **動作検証**:
  - `config.json` の値を変更して `/semiconductor-summary` を再実行し、指定した年月のファイルが生成されることを確認
  - `company` の値を変更した場合、出力ファイル名に反映されることを確認
- **確認事項**:
  - 定期実行時の `year`・`month` の自動更新（前月を自動セット）はMVP外で問題ないか
  - 設定ファイルのパスはSkill内に置く形（`.claude/skills/semiconductor-summary/config/config.json`）で問題ないか
