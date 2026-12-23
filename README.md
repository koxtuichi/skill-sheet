# 杉本 光一｜スキルシート

営業用のWeb職務経歴書。YAMLから静的HTMLを生成します。

- `data/profile.yaml`: 自己紹介、マネジメント実績、主要な自走領域
- `data/work.yaml`: 実務における技術・対応レベル・実務内容
- `data/career.yaml`: 職務経歴・担当内容
- `data/personal.yaml`: 個人開発と学習（対応レベル順）
- `scripts/build.py`: YAMLの読み込みとHTML生成
- `dist/index.html`: 生成されたプレビュー（自動生成、直接編集不要）

## ローカル確認
Python 3.12を使用します。

```sh
python -m pip install -r requirements.txt
python scripts/build.py
python -m http.server 8000 --directory dist
```

ブラウザで http://localhost:8000 を開きます。生成した `dist/index.html` は直接開いても検索機能が動作します。案件名・技術名から対応する項目へ移動できる内部リンクと、安定したアンカーIDはビルド時に生成されます。

## GitHub Pages
公開内容の確認後、Repository Settings → Pages → Source を **GitHub Actions** に設定します。初回は Actions → Build and deploy skill sheet → Run workflow。以降はmainのYAMLやビルドスクリプト変更で自動的にビルド・デプロイされます。

注意：GitHub Pagesのサイトはリポジトリが非公開でも公開される場合があります。公開前に職歴・実績の記載範囲を確認してください。非公開の顧客名、個人連絡先、契約単価、内部リポジトリURL等は追加しないでください。
