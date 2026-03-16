x-auto

# Kazu X投稿自動生成システム

「ちょっぴり将来不安な会社員」KazuのX投稿案を毎日自動生成します。

## 参照アカウント

| アカウント | 特徴 |
|---|---|
| @KenTana2020 | でんけん@JTC辞めた / 箇条書きバズ・AI×副業 |
| @rannakameguro | 会社員系リアル投稿 |
| @BATALEON007 | ただの銀行員 / 時事ネタ+短評・万バズ実績 |

## 投稿スケジュール

- **朝（7:00〜9:00）**: AIニュース + Kazuの本音コメント + URL
- **夜（21:30〜22:30）**: 共感・本音系・会社員あるある（URLなし）

## 使い方

### ローカルで実行

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_api_key_here
python generate_posts.py
```

生成結果は `posts/YYYY-MM-DD.md` に保存されます。

### GitHub Actionsで自動実行

1. リポジトリの Settings > Secrets に `ANTHROPIC_API_KEY` を追加
2. `.github/workflows/daily_posts.yml` が毎朝6:00 JST に自動実行
3. `posts/` ディレクトリに日付別の投稿案が蓄積される

## AIニュース文脈の更新

`ai_news_context.txt` に今日のAIニュースを書き込むと、朝投稿の参考にします。

## ファイル構成

```
x-auto/
├── generate_posts.py      # メイン生成スクリプト
├── character_profile.json # Kazuのキャラクター設定
├── reference_accounts.json # 参照アカウント分析
├── ai_news_context.txt    # 今日のAIニュース文脈
├── requirements.txt
├── posts/
│   └── YYYY-MM-DD.md      # 日付別の投稿案
└── .github/workflows/
    └── daily_posts.yml    # 自動実行ワークフロー
```
