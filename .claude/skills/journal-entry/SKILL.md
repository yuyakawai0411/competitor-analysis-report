---
name: journal-entry
description: どのリポジトリ・セッションからでも呼び出し、エンジニアの日々の作業・学習内容をprogramming_notesリポジトリの日誌として記録しcommit/pushする。Markdownのテキストまたはファイルを入力として渡すと、そこから日誌を生成する。既存の日誌ファイルに複数トピックが混在している場合はトピックごとに分割することもできる。「日誌を書いて」「今日やったことをまとめて」「日誌に残して」「この気づきをnoteにして」の際に日誌を作成し、「このファイルトピック混ざってて見づらいから分けて」「日誌を分割して」の際に既存日誌を分割する。 (類義語: journal, 日誌, 作業ログ, 学習ログ, work log, note, split)
argument-hint: "markdownテキスト、またはmarkdownファイルのパス（省略可）"
---

# Journal Entry

作業中のリポジトリに関わらず、日誌は常に固定の日誌リポジトリへ記録する。

## 設定

- 日誌リポジトリ（固定）: `/Users/y_kawai/project/personal/programming_notes`
- 保存先: `<日誌リポジトリ>/journal/YYYY-MM-DD/YYYY-MM-DD-vN.md`

## 使用タイミング

- 日誌の作成: 「日誌を書いて」「今日やったことを日誌にして」「〇〇について学んだことを記録して」「この気づきをnoteにして」
- 日誌の分割: 「このファイルトピック混ざってて見づらいから分けて」「日誌を分割して」
- 呼び出し元のディレクトリ（work用リポジトリなど）は問わない。日誌リポジトリが現在の作業ディレクトリでなくても実行する。

## Input

`$ARGUMENTS` として以下のいずれかを受け取る。

- **Markdownファイルのパス**: 既存の作業メモ・議事録などの `.md` ファイルへのパス。実在するファイルを指している場合はReadで読み込み、その内容を素材にする。
- **Markdownテキスト**: パスではなく直接書かれたMarkdown（または平文）テキスト。そのまま素材として扱う。
- **省略**: 引数が空の場合は、直前までの会話でユーザーと話していた内容を素材にする。

素材の分量や粒度に関わらず、[ワークフロー: 日誌を作成する](#ワークフロー-日誌を作成する)に従って [assets/template.md](assets/template.md) のフォーマットへ変換する。素材に情報が不足しているセクション（目標や学んだことなど）は、会話や素材から読み取れる範囲で埋め、憶測で水増ししない。

## ワークフロー: 日誌を作成する

### Step 1: 日誌リポジトリの存在確認

[設定](#設定)の日誌リポジトリのパスがこの環境に存在し、gitリポジトリであることを確認する。

```bash
[ -d /Users/y_kawai/project/personal/programming_notes/.git ] && echo OK || echo NG
```

成功条件: パスが存在し、gitリポジトリである。

エラー処理: 存在しない場合は、日誌リポジトリが見つからない旨をユーザーに伝えて処理を中断する（パスの誤りやこの環境での未clone等が考えられる）。

### Step 2: Inputの確定

`$ARGUMENTS` を確認し、[Input](#input) の分岐に従って素材（テキスト）を確定する。

成功条件: 日誌の元にするテキストが1つ確定している。

エラー処理: `$ARGUMENTS` が空で、直前の会話にも日誌にできる内容が無い場合は、何を日誌にしたいかをユーザーに尋ねて処理を中断する。

### Step 3: 対象日付の決定

対象の日付（通常は今日、素材内に別日付の言及があればそれ）を `YYYY-MM-DD` 形式で決定する。

成功条件: 日付が1つ確定している。

### Step 4: 作業ブランチの確認と最新化

現在のブランチ名を確認し、そのまま使うか `main` から新しいブランチを切るかをユーザーに確認する（無断でどちらかに決め打ちしない）。

```bash
git -C /Users/y_kawai/project/personal/programming_notes branch --show-current
```

- 取得したブランチ名を提示した上で、以下のどちらで進めるかユーザーに確認する。
  - A: 現状の作業ブランチ（`<現在のブランチ名>`）にそのまま追記する
  - B: `main` から本日日付ベースの新しいブランチ（例: `journal/<date>`）を切る
- Aが選ばれた場合:
  ```bash
  git -C /Users/y_kawai/project/personal/programming_notes pull --ff-only
  ```
- Bが選ばれた場合:
  ```bash
  git -C /Users/y_kawai/project/personal/programming_notes checkout main
  git -C /Users/y_kawai/project/personal/programming_notes pull --ff-only
  git -C /Users/y_kawai/project/personal/programming_notes checkout -b journal/<date>
  ```

成功条件: ユーザーがA/Bのいずれかを明確に選択し、選択に沿ったブランチにいる状態でexit code 0で終了している。

エラー処理: 失敗した場合（ローカルの未コミット変更、コンフリクト、ブランチ名の重複など）、無理に進めず、エラー内容をそのまま表示してユーザーに指示を仰ぎ、処理を中断する。

### Step 5: ファイル名の採番

`journal/<date>/` の既存ファイル数を確認し、`v0` から始まる連番を採番する（同日に既に `-v0.md` があれば次は `-v1.md`）。

```bash
ls /Users/y_kawai/project/personal/programming_notes/journal/<date>/ 2>/dev/null
```

成功条件: 未使用の `vN` が1つ確定している。

### Step 6: ドラフトの組み立て

[assets/template.md](assets/template.md) の構成に従い、frontmatter（`date`/`title`/`tags`/`summary`）と本文（タイトル/目標/どう解決したか/実際にやったこと・学んだこと）を埋めたドラフトを組み立てる。

- `tags` は技術キーワード（ツール名・パターン名）を中心にする。検索の主軸になるため自由記述だが具体的にする。
- `summary` は「何をやったか」だけでなく「どう解決・実現したか」まで含める。後で "howの再検索" に使われるため。

成功条件: frontmatterの4項目と本文の各セクションが、素材の内容に基づいて埋まっている（憶測での水増しはしない）。

### Step 7: ドラフトファイルの書き込み

保存先パス `<日誌リポジトリ>/journal/<date>/<date>-vN.md` にWriteでドラフトをそのまま書き込む（この時点ではgit未追跡のファイル）。

成功条件: ファイルが書き込まれている。

### Step 8: ユーザーへの確認

ファイルパスを提示し、内容を確認した上でこのまま保存してcommit・pushしてよいか尋ねる。ドラフト全文をチャットに貼り付けない（長文でプレビューが見づらくなるため、ファイルを直接開いて確認してもらう）。

成功条件: ユーザーから明確な承認を得る。

エラー処理:
- 修正依頼が来たら同じファイルをEditで直接書き換え、Step 8をやり直す。
- 「不要」「キャンセル」などで却下されたら、書き込んだファイルを削除して処理を終了する。

### Step 9: commit・push

日誌リポジトリでcommitとpushを行う。

```bash
cd /Users/y_kawai/project/personal/programming_notes
git add journal/<date>/<date>-vN.md
git commit -m "日誌: <title>"
git push -u origin HEAD
```

成功条件: `git push` がexit code 0で終了する。

エラー処理: `git push` が失敗する場合（認証エラーなど）、pushだけ諦め、commit済みである旨とエラー内容をユーザーに報告して終了する。

## ワークフロー: 既存の日誌を分割する

### Step 1: 対象ファイルの特定

`$ARGUMENTS` でパスが渡されていればそれ、無ければ直前の会話で言及されているファイルを対象とする。日誌リポジトリ配下の `journal/` にあるファイルであることを確認する。

成功条件: 実在するファイルパスが1つ特定できる。

エラー処理: 対象が特定できない、または `journal/` 配下のファイルでない場合は、対象ファイルをユーザーに確認して処理を中断する。

### Step 2: トピック境界の判断

対象ファイルを読み、見出し（`## タイトル` や本文中の話題の切れ目）からトピックの境界を判断する。frontmatterの `title`/`summary` が複数トピックを無理にまとめている場合はそれも境界の手がかりにする。

成功条件: 2つ以上のトピックに分割できることを確認している。

エラー処理: 分割すべき複数トピックが見つからない場合は、その旨をユーザーに報告して処理を中断する。

### Step 3: トピックごとの再構成

トピックごとに、[assets/template.md](assets/template.md) の構成でfrontmatter（`date`/`title`/`tags`/`summary`）と本文を再構成する。`date`は元ファイルのものを引き継ぐ。

成功条件: 全トピック分のfrontmatterと本文が、元ファイルの内容に基づいて揃っている。

### Step 4: ファイル名の決定と書き込み

保存先ファイル名を決める。

- 元ファイルの `vN` 番号はそのまま1つ目のトピックに使い、残りのトピックには同日の次の空き番号を新規に採番する（[Step 5: ファイル名の採番](#step-5-ファイル名の採番)の手順に従う）。
- 元ファイルは1つ目のトピック分の内容で上書きし、残りのトピックは新規ファイルとして書き込む。

成功条件: 分割後の全ファイルが書き込まれている。

### Step 5: ユーザーへの確認

変更・新規作成したファイルパス一覧をユーザーに提示する。内容はチャットに全文貼り付けず、ファイルを直接開いて確認してもらう。

成功条件: ユーザーから明確な承認を得る。

エラー処理:
- 修正依頼が来たら該当ファイルをEditで書き換え、Step 5をやり直す。
- 却下されたら、新規作成したファイルを削除し、元ファイルを分割前の内容に戻す。

### Step 6: commit・push

日誌リポジトリで変更・新規ファイルをまとめてcommitとpushを行う。

```bash
cd /Users/y_kawai/project/personal/programming_notes
git add journal/<date>/
git commit -m "日誌: <元のタイトルなど>を分割"
git push
```

成功条件: `git push` がexit code 0で終了する。

エラー処理: `git push` が失敗する場合（認証エラーなど）、pushだけ諦め、commit済みである旨とエラー内容をユーザーに報告して終了する。

## 日誌のフォーマット仕様

- 保存先: `journal/YYYY-MM-DD/YYYY-MM-DD-vN.md`（1トピック1ファイル。同日に複数トピックがあれば `v0`, `v1`, `v2`... と連番）
- frontmatter必須フィールド: `date`, `title`, `tags`, `summary`
- 本文構成は [assets/template.md](assets/template.md) に固定のテンプレートがあるので、それに沿う（見出し構成を勝手に変えない）。

## 参照

- 日誌テンプレート: [assets/template.md](assets/template.md)