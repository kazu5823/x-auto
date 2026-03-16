#!/usr/bin/env python3
"""
Kazu's X Post Generator
毎日のX投稿案を自動生成するスクリプト

参照アカウント:
- @KenTana2020 (でんけん@JTC辞めた)
- @rannakameguro
- @BATALEON007 (ただの銀行員)
"""

import json
import os
import sys
from datetime import datetime, date
from pathlib import Path
import anthropic

# ========== 設定 ==========
BASE_DIR = Path(__file__).parent
CHARACTER_PROFILE_PATH = BASE_DIR / "character_profile.json"
REFERENCE_ACCOUNTS_PATH = BASE_DIR / "reference_accounts.json"
POSTS_DIR = BASE_DIR / "posts"
AI_NEWS_CONTEXT_PATH = BASE_DIR / "ai_news_context.txt"

def load_json(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_text(path: Path) -> str:
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

def save_posts(posts: dict, target_date: date = None):
    if target_date is None:
        target_date = date.today()

    POSTS_DIR.mkdir(exist_ok=True)
    date_str = target_date.strftime("%Y-%m-%d")
    output_path = POSTS_DIR / f"{date_str}.md"

    lines = [
        f"# Kazu X投稿案 {date_str}",
        "",
        "---",
        "",
    ]

    for key, content in posts.items():
        lines.append(f"## {key}")
        lines.append("")
        lines.append(content)
        lines.append("")
        lines.append("---")
        lines.append("")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return output_path

def build_system_prompt(profile: dict, references: dict) -> str:
    verbal_habits = "、".join(profile["posting_style"]["verbal_habits"])
    tone_rules = "、".join(profile["posting_style"]["tone_rules"])
    philosophy = "、".join(profile["philosophy_keywords"])

    buzz_examples = []
    for acc in references["accounts"]:
        for ex in acc.get("buzz_examples", []):
            buzz_examples.append(
                f"【@{acc['handle']} バズ投稿例】\n{ex['text']}\n（{ex.get('engagement', '')}）"
            )

    learnings = []
    for acc in references["accounts"]:
        for l in acc.get("learnings_for_kazu", []):
            learnings.append(f"- {l}")

    common_resonates = "\n".join([f"- {x}" for x in references["common_patterns"]["what_resonates"]])
    common_formats = "\n".join([f"- {x}" for x in references["common_patterns"]["formats_that_work"]])

    return f"""あなたはXアカウント「ちょっぴり将来不安な会社員」Kazuの投稿を生成するAIアシスタントです。

## Kazuのキャラクター

**コンセプト**: {profile['account_concept']}
**タグライン**: {profile['tagline']}

**バックグラウンド**:
- {profile['background']['education']}
- {profile['background']['work_experience']}
- 現在: {profile['background']['current_role']}
- {profile['background']['personal']}
- 哲学: 「{profile['background']['philosophy']}」

**投稿スタイルのルール**:
- 字数: {profile['posting_style']['length']}（必ず守ること）
- フォーマット: {profile['posting_style']['format']}
- 口癖（自然に使う）: {verbal_habits}
- NG行為: {tone_rules}

**Kazuの哲学キーワード**: {philosophy}

---

## 参照アカウントから学んだバズパターン

### バズ投稿例（参考）
{chr(10).join(buzz_examples)}

### 学習ポイント
{chr(10).join(learnings)}

### 共感を呼ぶテーマ
{common_resonates}

### 効果的なフォーマット
{common_formats}

---

## 投稿生成のガイドライン

### 朝投稿（7:00〜9:00）
- AIニュース or AI関連の話題 + Kazuの本音・一言
- URLは末尾に（省略可）
- 「今日のAI情報：」から始めない（自然な語りかけ）
- 管理職・法務担当の目線でコメント
- 難しい用語は使わない

### 夜投稿（21:30〜22:30）
- URLなし
- 共感・本音・会社員あるある系
- 今日あったリアルな出来事 or 感じたこと
- 「〜かもしれない」「〜のかな」「まあ、わからないけど」を自然に使う
- 締めは余韻を残す

### 共通ルール
- 煽らない・説教しない
- 完璧じゃないKazuを見せる（できてない日も含める）
- 改行多め・短い文で区切る
- ターゲットは30〜40代会社員が「わかる〜」と思える内容

投稿案は各1案ずつ、本文のみ（タイトル・説明不要）で出力してください。"""

def generate_posts_for_date(target_date: date = None, ai_news: str = "") -> dict:
    if target_date is None:
        target_date = date.today()

    profile = load_json(CHARACTER_PROFILE_PATH)
    references = load_json(REFERENCE_ACCOUNTS_PATH)

    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    system_prompt = build_system_prompt(profile, references)

    date_str = target_date.strftime("%Y年%-m月%-d日")
    weekday_names = ["月", "火", "水", "木", "金", "土", "日"]
    weekday = weekday_names[target_date.weekday()]

    news_section = f"\n\n## 今日のAIニュース文脈（朝投稿に活用）\n{ai_news}" if ai_news else ""

    morning_prompt = f"""今日は{date_str}（{weekday}曜日）です。{news_section}

朝投稿案を1つ生成してください。
- 投稿本文のみ（余計な説明は不要）
- 150〜200字
- 改行多め
- AIニュース or AI活用の話題 + Kazuの本音コメント"""

    evening_prompt = f"""今日は{date_str}（{weekday}曜日）です。

夜投稿案を1つ生成してください。
- 投稿本文のみ（余計な説明は不要）
- 150〜200字
- 改行多め
- URLなし
- 共感・本音系・会社員あるある
- Kazuの口癖を自然に入れる"""

    # 朝投稿生成
    morning_response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=400,
        system=system_prompt,
        messages=[{"role": "user", "content": morning_prompt}]
    )
    morning_post = morning_response.content[0].text.strip()

    # 夜投稿生成
    evening_response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=400,
        system=system_prompt,
        messages=[{"role": "user", "content": evening_prompt}]
    )
    evening_post = evening_response.content[0].text.strip()

    # ボーナス：リプぶら下がり用の案も1つ生成
    reply_prompt = f"""今日は{date_str}（{weekday}曜日）です。

バズ投稿へのリプぶら下がり用の投稿案を1つ生成してください。
- 投稿本文のみ
- 50〜100字（短め）
- Kazuの視点・感想
- 自然に会話に入れるようなリプライ文として
- URL不要"""

    reply_response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=200,
        system=system_prompt,
        messages=[{"role": "user", "content": reply_prompt}]
    )
    reply_post = reply_response.content[0].text.strip()

    return {
        f"朝投稿案（{date_str} 7:00〜9:00）": morning_post,
        f"夜投稿案（{date_str} 21:30〜22:30）": evening_post,
        f"リプぶら下がり案（バズ投稿への返信用）": reply_post,
    }

def main():
    target_date = date.today()

    # 追加のAIニュース文脈があれば読み込む
    ai_news = load_text(AI_NEWS_CONTEXT_PATH)

    print(f"=== Kazu X投稿案生成 {target_date} ===\n")

    posts = generate_posts_for_date(target_date=target_date, ai_news=ai_news)

    output_path = save_posts(posts, target_date=target_date)

    print(f"投稿案を生成しました: {output_path}\n")

    for title, content in posts.items():
        print(f"【{title}】")
        print(content)
        print("\n" + "="*50 + "\n")

    return 0

if __name__ == "__main__":
    sys.exit(main())
