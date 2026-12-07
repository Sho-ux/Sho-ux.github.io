# Shoya Sasaki — Personal website & CV

個人ホームページと研究業績一覧を一つの Git リポジトリで管理する構成です。
公開サイト: https://sho-ux.github.io/

既存リモート: https://github.com/Sho-ux/Sho-ux.github.io.git

## 最初に：既存の Git 履歴を維持する

この配布ZIPには、最初に提供されたサイトZIPの `.git`（main ブランチ・origin・コミット履歴）が含まれています。更新内容は未コミットです。GitHub への接続・push は実行していません。

**現在のローカルリポジトリが手元にある場合は、その `.git` を維持する方法が最も安全です。** 既存フォルダのバックアップを作り、`git status` で未コミット変更を確認してから、更新版から `index.html`, `style.css`, `script.js`, `README.md`, `.gitignore`, `update.py`, `cv/`, `assets/files/cv.pdf` を追加・上書きしてください。既存の `.git` は上書きしません。プロフィール画像は変更していません。

新たにZIPを展開して使う場合は、展開した `Sho-ux.github.io` 内で次を確認します。

```bash
git status
git remote -v
git branch --show-current
git log -5 --oneline
git fetch origin
git status -sb
```

添付元のコミット以降に GitHub 側で更新した場合、最新のローカルクローンに更新ファイルを適用し直すか、差分を確認して統合してください。`git init`、新規リポジトリ作成、強制pushは不要です。

## 構成

```text
Sho-ux.github.io/
├── .git/                 元のサイトのGit管理情報
├── .gitignore
├── README.md
├── update.py             CVとHPの一括更新
├── index.html            個人ホームページ
├── style.css
├── script.js
├── icon_landscape.JPG
├── cv/
│   ├── publications.bib  研究業績の正本（ここを編集）
│   ├── profile.json      ORCID・Zenodoのリンク設定
│   ├── cv.tex            LaTeXテンプレート
│   ├── publications.tex  自動生成
│   └── updated.tex       自動生成
└── assets/files/
    └── cv.pdf            自動生成・サイト掲載用PDF（唯一の正本）
```

旧 `44_cv` リポジトリはこのサイトの更新には不要です。ただし、旧リポジトリの履歴や論文・講演資料の原本PDFを保持するため、削除せず別途保存してください。今回統合したのはCV生成に必要なソースと公開サイトのみで、旧CVリポジトリのGit履歴は統合していません。

## 日常の更新（Mac / TeX Live）

Python 3.9以上、MacTeX / TeX Live の `biber`, `uplatex`, `dvipdfmx`（日本語TeX、Harano Aji fonts）が必要です。Pythonの追加パッケージは不要です。

1. `cv/publications.bib` に業績を追加・修正します。
2. このリポジトリのルートで `python3 update.py` を実行します。
3. `assets/files/cv.pdf` と `index.html` の差分を確認します。

```bash
cd Sho-ux.github.io
python3 update.py
```

Biberで14件（初期状態）の業績を読み込み、`cv/publications.tex` と `cv/updated.tex` を生成し、upLaTeXでPDFをコンパイルします。同じデータでHTMLの業績一覧を更新し、`assets/files/cv.pdf` にPDFを書き出します。PDFを別フォルダにコピーする必要はありません。更新日は日本時間の実行日です。コンパイル用の中間ファイルは一時ディレクトリに作成し、残しません。

- CVのPDFだけ再生成: `python3 update.py --cv-only` （HTMLの更新日は変わらないため、公開前に通常の更新を実行してください。）
- 日付を指定: `python3 update.py --date 2026-12-07`
- コマンドの確認: `which biber uplatex dvipdfmx`。見つからない場合は MacTeX のインストールと PATH (`/Library/TeX/texbin`) を確認してください。

## 新しい業績を追加する

UTF-8で記載します。日本語の著者は `佐々木, 翔矢` のように姓・名をカンマで区切ります。著者間は `and` で区切ります。本人の名前は自動で強調されます。発表者本人と共著者を区別するため、`howpublished` を明記してください。

### 国際会議のテンプレート（例示、架空の内容です）

```bibtex
@misc{UniqueConferenceKey,
  author = {Sasaki, Shoya and Example, Name},
  title = {Title of your presentation},
  booktitle = {Conference name},
  eventdate = {YYYY-MM-DD/YYYY-MM-DD},
  venue = {City, Country},
  number = {Session ID},
  howpublished = {Oral},
  url = {https://example.org/program},
  entrysubtype = {international}
}
```

`eventdate` は実際の日付に置き換えてください。国内会議は `entrysubtype = {domestic}`、講演論文集に収録されたものは `@inproceedings` を使用します。プログラムや講演論文集の正式な著者順を優先します。`url` や `number` がなければ省略できます。

### 学術論文のテンプレート（例示、架空の内容です）

```bibtex
@article{UniqueJournalKey,
  author = {Sasaki, Shoya and Example, Name},
  title = {Title of your article},
  journal = {Journal name},
  date = {YYYY-MM-DD},
  volume = {1},
  pages = {1--10},
  doi = {actual-doi},
  entrysubtype = {journal}
}
```

実際の出版年月日・DOIに置き換えます。論文番号は `eid` を使います。従来の `year = {2026}` もBiberで読み込めます。arXiv版を紐付けたい場合は `eprint = {2508.01640}` と `eprinttype = {arxiv}`、コードURLは `usera = {https://github.com/...}` を使います。未出版プレプリントは `entrysubtype = {preprint}`。出版されたら重複を避けて journal に更新します。

### 分類の一覧

| entrysubtype | 分類 |
|---|---|
| `journal` | 査読付き学術論文 |
| `preprint` | 未公刊学術論文・プレプリント |
| `international` | 国際会議 |
| `domestic` | 国内講演会 |
| `software` | 公開研究ソフトウェア |
| `award` | 受賞歴 |
| `service` | 学術活動 |

`entrysubtype` は必須。各分類内は日付の新しい順（同日の場合はBibTeXでの記載順）です。`subtitle`, `note`, `url`, `doi`, `version` などは任意。`userb` は関連論文のDOI、`userc` は受賞名または活動説明の英訳に使用します。タイトルは正式表記を優先し、国内発表のタイトルは英語表示でも日本語の原題を維持します。

標準的なBibTeX / BibLaTeXのフィールドをBiberで読み込む方式です。CVのスタイルを自由に維持するため、biblatexで直接参考文献を印刷するのではなく、`publications.tex` を自動生成しています。一般の引用用データベースとは用途が異なり、受賞・学術活動なども混在しているため、ORCIDには全件をそのままインポートしないでください。

## ORCID・Zenodoを追加する

`cv/profile.json` の `orcid` にハイフン付きの自身のORCID iDを入力し、Zenodoの公開レコードURL等が確定したら `zenodo_url` に入力すると、HPのヘッダーにリンクが追加されます。未入力なら表示しません。

CLS_datasetのZenodo DOIを取得したら、`publications.bib` の `@software{CLSdataset,...}` に `doi`, `version`, `date` を追記してください。コードの実際の著者が確定した場合は `author` を入力します。現状はソフトウェアへの貢献と研究室リポジトリを記載しており、未確認の公開日・著者・DOIは入れていません。

## ウェブサイトへの反映

`update.py` が更新するHTMLは `BEGIN/END GENERATED WORKS`, `GENERATED PROFILES`, `GENERATED DATE` の範囲だけです。プロフィール、職歴、研究内容、デザインは従来どおり `index.html` / `style.css` で編集できます。自動生成ファイルを直接修正せず、正本のBibTeXや設定ファイルを編集してください。

```bash
# ローカルでサイトを確認（Ctrl+Cで終了）
python3 -m http.server 8000
# ブラウザで http://localhost:8000/ を開く
```

確認後、同じリポジトリで一度だけコミット・pushします。

```bash
git status
git diff
git add .gitignore README.md update.py cv/ index.html style.css script.js assets/files/cv.pdf
git diff --cached --stat
git commit -m "Unify CV and academic website"
git push origin main
```

GitHub Pagesの既存公開設定を引き継ぐ前提です。公開設定が main ブランチ / ルートを対象としている場合は設定変更不要です。公開リポジトリでは、`cv/` 内のソースや `.bib` も閲覧可能になるので、未公開論文、講演資料の原本、認証情報、個人メモは追加しないでください。`.gitignore` に `private/` を含めていますが、既に追跡されているファイルを非公開にする機能ではありません。

## 2026-12-07 の更新内容と確認事項

- 元CV・個人HP・添付講演論文を基準に更新。Scientific Reportsは2026年4月6日公開・正式題目・DOIに修正。arXivは出版版のリンクに統合。
- 第31回計算工学講演会と第203回HPC・第17回QS合同研究発表会の著者順は、添付の `c4_jsces31.pdf` と `c3_qs17.pdf` の正式な表記に合わせて修正。WCCMの英語氏名も添付要旨に合わせた。
- 元CVに記載のない共著2件を公式文献情報・学会プログラムで確認し追加（共著と明示）。
- 受賞歴は元CVのポスター著者順を維持。賞名の英訳は暫定。第39回計算力学講演会の詳細は元CVを維持（講演論文未添付）。
- CLS_datasetは公開研究ソフトウェアとして追加。論文に記載されたSoftware貢献を根拠とし、コード自体の全著者・初回公開日は未確定のため空欄。Zenodo DOI・ORCID iDは未確認のためリンクを仮作成していない。
- 元CVは「研究業績一覧」であり、職歴等はHPのCV欄で管理する方針を維持。
- 論文1、国際会議4、国内講演会6、ソフトウェア1、受賞1、学術活動1、合計14レコード。USNCCMの口頭・ポスターは一つにまとめた。
- 前回の統合版での検証：Biber・upLaTeX・dvipdfmxによるPDF生成、2ページのPDF目視確認、HTMLの操作・表示確認。今回の単一リポジトリ版では生成処理と配置を変更し、業績データとサイトのデザインは維持。

確認資料（公開情報）：
- 論文 https://doi.org/10.1038/s41598-026-44920-8
- コード https://github.com/mmc-research-group/CLS_dataset
- WCCM共著 https://wccm-eccomas2026.org/event/session/c81bcaaa-4184-11f1-986a-000c29ddfc0c
- 計算工学共著 https://jglobal.jst.go.jp/detail?JGLOBAL_ID=202602218857886003
- QS研究発表会 https://www.ipsj.or.jp/kenkyukai/event/hpc203qs17.html
- JST受賞 https://note-moonshot.jst.go.jp/n/n5d0eada5e721
