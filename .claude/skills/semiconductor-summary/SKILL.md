---
name: semiconductor-summary
description: 半導体メーカー（Infineon / Texas Instruments / STMicroelectronics）の新製品・工場動向・他社提携情報を自動収集し、月別サマリーをテキストファイルとして生成する。config.json で対象会社（複数指定可）・対象年月を指定するか、mode を "auto" にして当月・先月を自動収集する。副作用（ファイル書き込み）を伴うため手動実行専用。
argument-hint: "[なし - config.json で設定]"
disable-model-invocation: true
allowed-tools: "WebFetch WebSearch Read Write Bash"
---

# semiconductor-summary

半導体メーカーの月次動向サマリーを自動生成するSkillです。
`config.json` を読み込み、対象期間の**新製品情報**・**工場動向**（新設・増設・稼働開始等）・**他社との提携・協業**（MoU・共同開発・資本業務提携等）を、対象会社の公式HPと複数の業界メディアから収集して構造化レポートを生成します。

対応会社は Infineon・Texas Instruments・STMicroelectronics の3社です（それ以外の会社は将来拡張）。`company` には1社のみ（文字列）または複数社（配列）を指定でき、複数社指定時は各社を同時に（同じ対象期間で）処理する。会社ごとの検索先は以下の通り固定されている。

| `company` の指定値 | 公式サイト検索先ドメイン | 公式サイトURL（ヘッダー記載用） | 日本語検索名 | ファイル名用スラッグ |
|---|---|---|---|---|
| `"Infineon"` | `infineon.com` | https://www.infineon.com/ja | インフィニオン | `Infineon` |
| `"Texas Instruments"` | `ti.com` | https://www.ti.com/ | テキサス・インスツルメンツ（TI） | `TI` |
| `"STMicroelectronics"` | `st.com` | https://www.st.com/ja/ | STマイクロエレクトロニクス（ST） | `STMicro` |

## 情報源一覧

対象会社の公式HP（上表）に加え、以下の業界メディアを情報源として使用する。EE Times JapanはStep 4で、それ以外の5媒体（日本語3媒体・海外2媒体）はStep 5でまとめて検索する。

| 情報源 | 検索先ドメイン | 参考URL | 言語 |
|---|---|---|---|
| EE Times Japan | `eetimes.itmedia.co.jp` | https://eetimes.itmedia.co.jp/ | 日本語 |
| セミコンポータル | `semiconportal.com` | https://www.semiconportal.com/ | 日本語 |
| TECH+（マイナビニュース・半導体） | `news.mynavi.jp` | https://news.mynavi.jp/techplus/category/semiconductor/ | 日本語 |
| 電子デバイス産業新聞 | `sangyo-times.jp` | https://www.sangyo-times.jp/scn/ | 日本語 |
| TrendForce | `trendforce.com` | https://www.trendforce.com/ | 英語 |
| SemiAnalysis | `semianalysis.com` | https://www.semianalysis.com/ | 英語 |

## 設定ファイルの場所

```
.claude/skills/semiconductor-summary/config/config.json
```

## 実行ステップ

### Step 1: 設定ファイルの読み込み・検証

`Read` ツールで `.claude/skills/semiconductor-summary/config/config.json` を読み込み、以下の項目を取得する。

| フィールド | 説明 | 例 |
|-----------|------|----|
| `company` | 対象会社名。文字列（1社）または文字列の配列（複数社同時処理）（`"Infineon"` / `"Texas Instruments"` / `"STMicroelectronics"` のいずれかまたはその組み合わせ） | `["Infineon", "Texas Instruments", "STMicroelectronics"]` |
| `mode` | 実行モード（省略可、省略時は `"manual"` 扱い） | `"manual"` または `"auto"` |
| `year` | 対象年（整数、`mode: "manual"` の場合必須） | `2026` |
| `month` | 対象月（整数、`mode: "manual"` の場合必須） | `4` |

- ファイルが存在しない場合：「設定ファイルが見つかりません: .claude/skills/semiconductor-summary/config/config.json」と表示して**中断**する。
- JSON形式が不正な場合：「config.json の形式が正しくありません。company・mode（省略可）・year・month の項目を確認してください。」と表示して**中断**する。
- `company` が文字列の場合は1要素の配列として扱い、以降は常に配列として処理する（重複除去する。同じ会社が2回指定されても1回分として扱う）。
- 配列内のいずれかの値が `"Infineon"`・`"Texas Instruments"`・`"STMicroelectronics"` のどれとも完全一致しない場合：「このSkillは Infineon / Texas Instruments / STMicroelectronics 専用です。company には対応会社名のみ指定してください（指定値に含まれる非対応の会社: {不正な値のリスト}）。」と表示して**中断**する（現時点でこの3社のみ対応のため）。
- 配列が空の場合：「company に対象会社を1社以上指定してください。」と表示して**中断**する。
- 以降の Step 3〜7 は、`company` 配列内の**各会社ごとに1回ずつ**実行する（詳細はStep 2参照）。上記の会社別対応表（公式サイト検索先ドメイン・公式サイトURL・日本語検索名・ファイル名用スラッグ）から、処理中の会社に対応する行を参照する。
- `mode` が指定されている場合、値は `"manual"` または `"auto"` のいずれかでなければならない。それ以外の値の場合：「mode には \"manual\" または \"auto\" を指定してください（指定値: {mode}）。」と表示して**中断**する。
- `mode` が `"auto"` の場合、`year`・`month` は無視してよい（存在しなくてもエラーにしない）。
- `mode` が `"manual"`、または `mode` が省略されている場合（従来どおりの挙動）：
  - year・month が数値でない、または month が 1〜12 の範囲外の場合：「year・month に正しい値を設定してください。」と表示して**中断**する。

### Step 2: 対象期間の算出

`mode` に応じて、対象期間のリストを算出する。以降の Step 3〜8 は、**Step 1 で確定した会社配列 × この期間リストの組み合わせごとに1回ずつ**（＝出力ファイルも「会社×期間」の組み合わせごとに1つずつ）実行する。処理順序は会社ごとにまとめて進める（例: Infineonの当月分→Infineonの先月分→Texas Instrumentsの当月分→…）。

**`mode: "manual"`（または省略）の場合:**

Step 1 で取得した year・month から対象期間を1件算出する。

- 月初: `YYYY-MM-01`
- 月末: その月の最終日（例: 2月は28日または29日）

例: year=2026, month=4 → 対象期間: `2026-04-01` 〜 `2026-04-30`

未来の年月が指定されていても特別なチェックは行わない（該当情報が無ければ「情報なし」として処理される）。

**`mode: "auto"` の場合:**

今日の日付（システムの現在日付。`date` コマンド等で取得）を基準に、**当月**と**先月**の2期間を算出する。

- 当月: 今日が属する年月の月初〜月末
- 先月: 当月の1ヶ月前の年月の月初〜月末（1月の場合は前年12月になる年跨ぎに注意する）

例: 今日が 2026-08-09 の場合 → 対象期間: `2026-08-01`〜`2026-08-31`（当月）、`2026-07-01`〜`2026-07-31`（先月）の2件。

複数会社を指定した場合、会社ごとに「当月分→先月分」の順で処理する（output/summaries/error.log への追記は全会社共通で、実行を通じて追記し続ける）。

### 収集対象の3カテゴリ

このSkillは以下3カテゴリの情報を収集する。Step 3・4 の検索は、原則としてカテゴリごとに個別のクエリを実行する（1つのクエリで済ませて他カテゴリを見落とさない）。Step 5（その他業界メディア）は情報源数が多いため、カテゴリを個別クエリにはせず1ソース1クエリに統合する（詳細はStep 5参照）。

| カテゴリ | 該当する発表の例 | 収集基準 |
|---|---|---|
| 新製品 | 新製品・新技術の発表 | **スペック情報の有無**で判定する。半導体製品は価格が公表されないことが一般的なため、**価格情報の有無は判定基準にしない**（価格は取得できれば記載するのみで、無ければStep 6の通り「情報なし」とする）。 |
| 工場動向 | 工場の新設・増設・稼働開始・投資額発表など | **具体的な拠点名・場所・投資額・稼働時期のいずれかを伴う発表**を対象とする。決算発表内での一般的な言及（「生産能力を強化する」等、固有情報を伴わないもの）は対象外とする。 |
| 提携・協業 | 他社との技術提携、共同開発、MoU、資本業務提携、買収など | **提携・協業の相手先企業名と、対象領域・目的が明記されている発表**を対象とする。単なる「協業を検討」等の憶測記事は対象外とする。 |

### Step 3: 対象会社の公式HPからの情報収集

対象期間ごとに、`WebSearch` と `WebFetch` を使って以下の手順で情報を収集する。クエリ中の `{domain}` は会社別対応表の「公式サイト検索先ドメイン」、`{jp_name}` は「日本語検索名」を用いる。

1. `WebSearch` で、上記3カテゴリそれぞれについて以下のクエリを実行する:
   - **新製品**: `site:{domain} "{company}" new product {year}-{month:02d}` / `{company} 新製品 {year}年{month}月`
   - **工場動向**: `site:{domain} "{company}" factory OR plant OR fab {year}-{month:02d}` / `{company} 工場 {year}年{month}月`
   - **提携・協業**: `site:{domain} "{company}" partnership OR collaboration OR acquisition {year}-{month:02d}` / `{company} 提携 OR 協業 OR 買収 {year}年{month}月`
   （日本語記事も拾うため、上記の日本語クエリは `{company}` の代わりに `{jp_name}` でも同様に検索する）
2. 検索結果から、**発表日・掲載日**が対象期間（月初〜月末）内のページを特定する（製品のリリース予定日や工場の稼働予定日ではなく、情報が公開された日で判定する）。カテゴリごとの収集基準は上表「収集対象の3カテゴリ」に従う。
3. 各URLに対して `WebFetch` でページ内容を取得し、カテゴリに応じて以下の情報を抽出する:
   - 新製品: 製品名 / スペック概要 / 価格 / リリース（日程・予定） / 対象マーケット / 情報源URL
   - 工場動向: 拠点名・場所 / 概要（投資額・稼働時期・生産品目・生産能力など） / 対象マーケット（想定される用途・需要領域） / 情報源URL
   - 提携・協業: 提携先企業名 / 概要（提携内容・目的・対象領域） / 対象マーケット（想定される用途・需要領域） / 情報源URL
4. アクセスに失敗した場合は `output/summaries/error.log` に追記してスキップする。

### Step 4: EE Times Japanからの情報収集

同じ対象期間について、`WebSearch` と `WebFetch` を使って以下の手順で情報を収集する。クエリ中の `{jp_name}` は会社別対応表の「日本語検索名」を用いる。

1. `WebSearch` で、3カテゴリそれぞれについて以下のクエリを実行する:
   - **新製品**: `site:eetimes.itmedia.co.jp {company} {year}年{month}月` / `site:eetimes.itmedia.co.jp {jp_name} {year}-{month:02d}`
   - **工場動向**: `site:eetimes.itmedia.co.jp {jp_name} 工場 {year}年{month}月`
   - **提携・協業**: `site:eetimes.itmedia.co.jp {jp_name} 提携 OR 協業 OR 買収 {year}年{month}月`
2. 検索結果から、**記事の公開日**が対象期間内の記事URLを特定する。
3. 各URLに対して `WebFetch` でページ内容を取得し、Step 3 で取得済みの情報を補完する。新たなエントリ（新製品・工場動向・提携のいずれか）が見つかった場合は追加する。
4. アクセスに失敗した場合は `output/summaries/error.log` に追記してスキップする。

### Step 5: その他業界メディアからの情報収集

[情報源一覧](#情報源一覧)のEE Times Japan以外の5媒体（セミコンポータル・TECH+・電子デバイス産業新聞・TrendForce・SemiAnalysis）について、`WebSearch` と `WebFetch` を使って同じ対象期間の情報を収集する。情報源数が多いため、Step 3・4 と異なりカテゴリ別クエリには分けず、1媒体につき1クエリで新製品・工場動向・提携協業をまとめて検索する。

1. 日本語メディア（セミコンポータル・TECH+・電子デバイス産業新聞）は `WebSearch` で以下のクエリを実行する（`{source_domain}` は情報源一覧の「検索先ドメイン」、`{jp_name}` は会社別対応表の「日本語検索名」）:
   - `site:{source_domain} {jp_name} {year}年{month}月`
2. 海外メディア（TrendForce・SemiAnalysis）は `WebSearch` で以下のクエリを実行する:
   - `site:{source_domain} "{company}" {year}-{month:02d}`
3. 検索結果から、**記事の公開日**が対象期間内の記事URLを特定する。1媒体1クエリのため、該当記事が新製品・工場動向・提携協業のどのカテゴリに当たるかは記事内容から判断する（カテゴリごとの収集基準は[収集対象の3カテゴリ](#収集対象の3カテゴリ)に従う）。
4. 各URLに対して `WebFetch` でページ内容を取得し、Step 3・4 で取得済みの情報を補完する。新たなエントリが見つかった場合は追加する。同一の発表がStep 3・4と重複して見つかった場合は、エントリを重複させず1件にまとめる（情報源URLは最初に見つかったものを優先し、他媒体の記事は補完情報として活用する）。
5. アクセスに失敗した場合は `output/summaries/error.log` に追記してスキップする。

### Step 6: サマリーの生成

対象期間ごとに、Step 3・4・5 で収集した情報をもとに、以下のフォーマットで各エントリを生成する。カテゴリ（新製品・工場動向・提携協業）に関わらず共通のフォーマットを使い、「名称」「概要」「日程」の中身をカテゴリに応じて埋める。

**情報が取得できなかったフィールドは「情報なし」と記載すること。**

```
==============================
種別: {新製品 / 工場動向 / 提携協業}
名称: {製品名 / 拠点名・場所 / 提携先企業名}
------------------------------
概要          : {スペック概要 / 工場の概要（投資額・稼働時期・生産品目等） / 提携の概要（内容・目的・対象領域）}
価格          : {価格 または 情報なし（新製品以外は基本的に「情報なし」）}
日程          : {リリース日程・予定 / 稼働開始・完成予定時期 / 提携開始時期・発表日 または 情報なし}
対象マーケット: {対象マーケット}
競合との差分  : {LLMの知識に基づく推論。新製品なら主要競合製品とのスペック差、工場動向なら他社の生産拠点動向との比較、提携協業なら他社の類似提携動向との比較を記載。リアルタイムの他社データではない参考情報である旨を付記する}
情報源URL     : {URL}
取得日        : {今日の日付 YYYY-MM-DD}
==============================
```

**収集情報が0件の場合:**
エントリを生成する代わりに以下のテキストをサマリーファイルに書き込む:
```
対象期間（{月初} 〜 {月末}）内に {company} の新製品・工場動向・提携協業の情報は見つかりませんでした。
```

### Step 7: ファイル保存

対象期間（月）ごとに、以下のフォーマットでサマリーファイルを `Write` ツールで保存する。既存ファイルがある場合は**上書き**する（同月・同社の再実行は最新の収集結果に置き換える想定）。`mode: "auto"` の場合は当月分・先月分でそれぞれ別ファイルを生成する。ファイルパス・ヘッダー中の `{slug}` は会社別対応表の「ファイル名用スラッグ」、`{official_url}` は「公式サイトURL（ヘッダー記載用）」を用いる。

**ファイルパス:**
```
output/summaries/{YYYY}-{MM}_{slug}.txt
```

例: `output/summaries/2026-04_Infineon.txt`、`output/summaries/2026-07_TI.txt`

**ファイルヘッダー（サマリーファイルの先頭に追記）:**
```
# {company} 動向サマリー（新製品・工場動向・提携協業）
# 対象期間: {月初} 〜 {月末}
# 生成日時: {今日の日付}
# 情報源: {company}公式HP ({official_url}) / EE Times Japan (https://eetimes.itmedia.co.jp/) / セミコンポータル (https://www.semiconportal.com/) / TECH+ (https://news.mynavi.jp/techplus/category/semiconductor/) / 電子デバイス産業新聞 (https://www.sangyo-times.jp/scn/) / TrendForce (https://www.trendforce.com/) / SemiAnalysis (https://www.semianalysis.com/)
# エントリ数: {件数}（内訳: 新製品 {新製品件数} / 工場動向 {工場動向件数} / 提携協業 {提携協業件数}）
==============================
```

書き込みに失敗した場合は「ファイルの保存に失敗しました: {ファイルパス}」と表示して終了する。

### Step 8: 自動品質チェック

対象期間ごとに、`Bash` ツールで以下のコマンドを実行し、Step 7 で保存したファイルを検証する。

```bash
python .claude/skills/semiconductor-summary/scripts/validate.py output/summaries/{YYYY}-{MM}_{slug}.txt
```

チェック内容（`validate.py` 内部で判定）:

| チェック項目 | 条件 |
|-------------|------|
| 必須フィールドの存在 | 全エントリに「種別」「名称」「概要」「対象マーケット」「競合との差分」「情報源URL」「取得日」が存在する |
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

処理完了後、「会社×対象期間」の組み合わせごとに以下を表示する（`mode: "auto"` の場合は各会社について当月分・先月分の2回分、複数会社指定時はさらに会社数分を表示する）:

```
完了: output/summaries/{YYYY-MM}_{slug}.txt を生成しました。
エントリ数: {件数}
品質チェック: {パス数}/{チェック数} 項目クリア
```

全ての組み合わせの処理が終わったら、最後に処理した会社・期間・エントリ数の一覧を簡潔にまとめて表示する。
