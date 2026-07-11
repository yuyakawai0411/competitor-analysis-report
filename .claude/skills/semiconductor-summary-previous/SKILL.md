---
name: semiconductor-summary
description: インフィニオン（Infineon）の新製品情報を自動収集し、月別サマリーをテキストファイルとして生成する。config.json で対象年月・会社名を指定して実行する。副作用（ファイル書き込み）を伴うため手動実行専用。
argument-hint: "[なし - config.json で設定]"
disable-model-invocation: true
allowed-tools: "WebFetch WebSearch Read Write Bash"
---

# semiconductor-summary

インフィニオン（Infineon）の月次新製品サマリーを自動生成するSkillです。
`config.json` を読み込み、対象期間の新製品情報を2つの情報源から収集して構造化レポートを生成します。

## 設定ファイルの場所

```
.claude/skills/semiconductor-summary/config/config.json
```

## 実行ステップ

### Step 1: 設定ファイルの読み込み

`Read` ツールで `.claude/skills/semiconductor-summary/config/config.json` を読み込み、以下の3項目を取得する。

| フィールド | 説明 | 例 |
|-----------|------|----|
| `company` | 対象会社名 | `"Infineon"` |
| `year` | 対象年（整数） | `2026` |
| `month` | 対象月（整数） | `4` |

- ファイルが存在しない場合：「設定ファイルが見つかりません: .claude/skills/semiconductor-summary/config/config.json」と表示して**中断**する。
- JSON形式が不正な場合：「config.json の形式が正しくありません。company・year・month の3項目が必要です。」と表示して**中断**する。
- year・month が数値でない、または month が 1〜12 の範囲外の場合：「year・month に正しい値を設定してください。」と表示して**中断**する。

### Step 2: 対象期間の算出

Step 1 で取得した year・month から対象期間を算出する。

- 月初: `YYYY-MM-01`
- 月末: その月の最終日（例: 2月は28日または29日）

例: year=2026, month=4 → 対象期間: `2026-04-01` 〜 `2026-04-30`

### Step 3: インフィニオン公式HPからの情報収集

`WebSearch` と `WebFetch` を使って以下の手順で情報を収集する。

1. `WebSearch` で以下のクエリを実行する:
   - `site:infineon.com "{company}" new product {year}-{month:02d}`
   - `Infineon 新製品 {year}年{month}月`
2. 検索結果から対象期間（月初〜月末）に公開された新製品ページのURLを特定する。
3. 各URLに対して `WebFetch` でページ内容を取得し、以下の情報を抽出する:
   - 製品名
   - スペック概要
   - 価格
   - リリース（日程・予定）
   - 対象マーケット
   - 情報源URL
4. アクセスに失敗した場合は `output/summaries/error.log` にエラーを追記してスキップする。

### Step 4: EE Timesからの情報収集

`WebSearch` と `WebFetch` を使って以下の手順で情報を収集する。

1. `WebSearch` で以下のクエリを実行する:
   - `site:eetimes.itmedia.co.jp Infineon {year}年{month}月`
   - `site:eetimes.itmedia.co.jp インフィニオン {year}-{month:02d}`
2. 検索結果から対象期間内の記事URLを特定する。
3. 各URLに対して `WebFetch` でページ内容を取得し、Step 3 で取得済みの製品情報を補完する。新たな製品が見つかった場合はエントリを追加する。
4. アクセスに失敗した場合は `output/summaries/error.log` にエラーを追記してスキップする。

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
競合との差分  : {LLMによる推論。主要競合製品との特徴・スペックの違いを記載}
情報源URL     : {URL}
取得日        : {今日の日付 YYYY-MM-DD}
==============================
```

**収集情報が0件の場合:**
エントリを生成する代わりに以下のテキストをサマリーファイルに書き込む:
```
対象期間（{月初} 〜 {月末}）内に {company} の新製品情報は見つかりませんでした。
```

### Step 6: 自動品質チェック

生成したサマリー内容に対して以下をチェックする。チェック失敗時はコンソールに警告を表示するが、処理は続行する。

| チェック項目 | 条件 | 警告メッセージ |
|-------------|------|---------------|
| 必須フィールドの存在 | 全エントリに「製品名」「スペック概要」「対象マーケット」「競合との差分」「情報源URL」「取得日」が存在する | `[警告] 必須フィールドが不足しているエントリがあります` |
| 情報源URL記載 | 全エントリに有効なURLが含まれる | `[警告] 情報源URLが記載されていないエントリがあります` |
| 取得日記載 | 全エントリに取得日が記載されている | `[警告] 取得日が記載されていないエントリがあります` |
| 取得件数 | エントリ数が0件 | `[警告] 取得件数が0件です。情報源への接続を確認してください` |

### Step 7: ファイル保存

以下のフォーマットでサマリーファイルを `Write` ツールで保存する。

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

### Step 8: メール送信

`Bash` ツールで以下のコマンドを実行し、生成したレポートをメールで送信する。

```bash
python .claude/skills/semiconductor-summary/scripts/send_email.py {company} {year} {month}
```

- 送信先・SMTP設定は `.claude/skills/semiconductor-summary/config/email_config.json` から読み込む。
- Gmail認証情報は環境変数 `GMAIL_ADDRESS` と `GMAIL_APP_PASSWORD` から読み込む。
- 送信成功時は「送信完了: {件名}」と表示する。
- 以下のエラーが発生した場合はコンソールに表示して終了する:
  - 環境変数未設定: 「環境変数 GMAIL_ADDRESS/GMAIL_APP_PASSWORD が設定されていません。」
  - レポートファイル未存在: 「レポートが見つかりません: {ファイルパス}」
  - SMTP送信失敗: 「メール送信エラー: {エラー内容}」

## エラーログのフォーマット

`output/summaries/error.log` への追記フォーマット:

```
[{YYYY-MM-DD HH:MM}] ERROR: {URL} へのアクセスに失敗しました。({エラー内容})
```

## 完了時の出力

処理完了後、以下を表示する:

```
完了: output/summaries/{YYYY-MM}_{company}.txt を生成しました。
エントリ数: {件数}
品質チェック: {パス数}/{チェック数} 項目クリア
メール送信: 送信完了 → {送信先メールアドレス}
```
