---
name: semiconductor-summary
description: インフィニオン（Infineon）の新製品情報を自動収集し、月別サマリーをテキストファイルとして生成する。config.json で対象年月を指定して実行する。副作用（ファイル書き込み）を伴うため手動実行専用。
argument-hint: "[なし - config.json で設定]"
disable-model-invocation: true
allowed-tools: "WebFetch WebSearch Read Write Bash"
---

# semiconductor-summary

インフィニオン（Infineon）の月次新製品サマリーを自動生成するSkillです。
`config.json` を読み込み、対象期間の新製品情報を2つの情報源から収集して構造化レポートを生成します。

対象会社はInfineonに固定したMVPです（複数社対応は将来拡張）。

## 設定ファイルの場所

```
.claude/skills/semiconductor-summary/config/config.json
```

## 実行ステップ

### Step 1: 設定ファイルの読み込み・検証

`Read` ツールで `.claude/skills/semiconductor-summary/config/config.json` を読み込み、以下の3項目を取得する。

| フィールド | 説明 | 例 |
|-----------|------|----|
| `company` | 対象会社名 | `"Infineon"` |
| `year` | 対象年（整数） | `2026` |
| `month` | 対象月（整数） | `4` |

- ファイルが存在しない場合：「設定ファイルが見つかりません: .claude/skills/semiconductor-summary/config/config.json」と表示して**中断**する。
- JSON形式が不正な場合：「config.json の形式が正しくありません。company・year・month の3項目が必要です。」と表示して**中断**する。
- year・month が数値でない、または month が 1〜12 の範囲外の場合：「year・month に正しい値を設定してください。」と表示して**中断**する。
- `company` が `"Infineon"` と完全一致しない場合：「このSkillはInfineon専用です。company には \"Infineon\" を指定してください（指定値: {company}）。」と表示して**中断**する（MVPは複数社対応前のため）。

### Step 2: 対象期間の算出

Step 1 で取得した year・month から対象期間を算出する。

- 月初: `YYYY-MM-01`
- 月末: その月の最終日（例: 2月は28日または29日）

例: year=2026, month=4 → 対象期間: `2026-04-01` 〜 `2026-04-30`

未来の年月が指定されていても特別なチェックは行わない（該当情報が無ければ「新製品なし」として処理される）。

### Step 3: インフィニオン公式HPからの情報収集

`WebSearch` と `WebFetch` を使って以下の手順で情報を収集する。

1. `WebSearch` で以下のクエリを実行する:
   - `site:infineon.com "{company}" new product {year}-{month:02d}`
   - `Infineon 新製品 {year}年{month}月`
2. 検索結果から、**発表日・掲載日**が対象期間（月初〜月末）内のページを特定する（製品のリリース予定日ではなく、情報が公開された日で判定する）。
   - 「新製品かどうか」の判定は**スペック情報の有無**で行う。半導体製品は価格が公表されないことが一般的なため、**価格情報の有無は新製品判定の基準にしない**（価格は取得できたフィールドとして記載するのみで、無ければStep 5の通り「情報なし」とする）。
3. 各URLに対して `WebFetch` でページ内容を取得し、以下の情報を抽出する:
   - 製品名
   - スペック概要
   - 価格
   - リリース（日程・予定）
   - 対象マーケット
   - 情報源URL
4. アクセスに失敗した場合は `output/summaries/error.log` に追記してスキップする。

### Step 4: EE Timesからの情報収集

`WebSearch` と `WebFetch` を使って以下の手順で情報を収集する。

1. `WebSearch` で以下のクエリを実行する:
   - `site:eetimes.itmedia.co.jp Infineon {year}年{month}月`
   - `site:eetimes.itmedia.co.jp インフィニオン {year}-{month:02d}`
2. 検索結果から、**記事の公開日**が対象期間内の記事URLを特定する。
3. 各URLに対して `WebFetch` でページ内容を取得し、Step 3 で取得済みの製品情報を補完する。新たな製品が見つかった場合はエントリを追加する。
4. アクセスに失敗した場合は `output/summaries/error.log` に追記してスキップする。

### Step 5: サマリーの生成

Step 3・4 で収集した情報をもとに、以下のフォーマットで各製品エントリを生成する。

**情報が取得できなかったフィールドは「情報なし」と記載すること。**

```
==============================
製品名: {製品名}
------------------------------
スペック概要  : {スペック概要}
価格          : {価格 または 情報なし}
リリース      : {リリース日程・予定 または 情報なし}
対象マーケット: {対象マーケット}
競合との差分  : {LLMの知識に基づく推論。主要競合製品との特徴・スペックの違いを記載。リアルタイムの他社データではない参考情報である旨を付記する}
情報源URL     : {URL}
取得日        : {今日の日付 YYYY-MM-DD}
==============================
```

**収集情報が0件の場合:**
エントリを生成する代わりに以下のテキストをサマリーファイルに書き込む:
```
対象期間（{月初} 〜 {月末}）内に {company} の新製品情報は見つかりませんでした。
```

### Step 6: ファイル保存

以下のフォーマットでサマリーファイルを `Write` ツールで保存する。既存ファイルがある場合は**上書き**する（同月の再実行は最新の収集結果に置き換える想定）。

**ファイルパス:**
```
output/summaries/{YYYY}-{MM}_{company}.txt
```

例: `output/summaries/2026-04_Infineon.txt`

**ファイルヘッダー（サマリーファイルの先頭に追記）:**
```
# {company} 新製品サマリー
# 対象期間: {月初} 〜 {月末}
# 生成日時: {今日の日付}
# 情報源: インフィニオン公式HP (https://www.infineon.com/ja) / EE Times (https://eetimes.itmedia.co.jp/)
# エントリ数: {件数}
==============================
```

書き込みに失敗した場合は「ファイルの保存に失敗しました: {ファイルパス}」と表示して終了する。

### Step 7: 自動品質チェック

`Bash` ツールで以下のコマンドを実行し、Step 6 で保存したファイルを検証する。

```bash
python .claude/skills/semiconductor-summary/scripts/validate.py output/summaries/{YYYY}-{MM}_{company}.txt
```

チェック内容（`validate.py` 内部で判定）:

| チェック項目 | 条件 |
|-------------|------|
| 必須フィールドの存在 | 全エントリに「製品名」「スペック概要」「対象マーケット」「競合との差分」「情報源URL」「取得日」が存在する |
| 情報源URL記載 | 全エントリに有効なURLが含まれる |
| 取得日記載 | 全エントリに取得日が記載されている |
| 取得件数 | エントリ数が0件でないか |

チェック失敗時はスクリプトの標準出力に警告が表示されるが、**処理は中断しない**（ファイルは既に保存済みのため）。

## エラーログのフォーマット

`output/summaries/error.log` への追記フォーマット（実行のたびに追記し、上書きしない）:

```
[{YYYY-MM-DD HH:MM}] ERROR: {URL} へのアクセスに失敗しました。({エラー内容})
```

## 完了時の出力

処理完了後、以下を表示する:

```
完了: output/summaries/{YYYY-MM}_{company}.txt を生成しました。
エントリ数: {件数}
品質チェック: {パス数}/{チェック数} 項目クリア
```
