# AI Skills Library

[![Validate skills](https://github.com/oki710/ai-skills-library/actions/workflows/validate.yml/badge.svg)](https://github.com/oki710/ai-skills-library/actions/workflows/validate.yml)

複数のAIエージェントで再利用できる、公開向けのAgent Skillsライブラリです。各スキルは、YAML frontmatter付きの `SKILL.md` として管理します。

このリポジトリには、個人情報、秘密情報、組織や家庭の環境に固有のホスト名・IPアドレス・パスを含めません。

## 収録スキル

| スキル | 用途 |
|---|---|
| [`japanese-text-editor`（添削次郎）](skills/japanese-text-editor/SKILL.md) | 意味・条件・トーンを保って日本語を添削する。[Cursorでの使い方](docs/cursor-tensaku-jiro.md) |
| [`prompt-optimizer`](skills/prompt-optimizer/SKILL.md)（プロンプト改善太郎） | LLM・Cursor向けの依頼を、目的・制約・検証が明確なプロンプトへ改善し、必要なら上限付き実行ループも設計する |
| [`infrastructure-change-reviewer`](skills/infrastructure-change-reviewer/SKILL.md) | インフラ変更案の影響、前提、ロールバック、検証方法を確認する |
| [`prompt-improver-saburo`（プロンプト改善三郎）](skills/prompt-improver-saburo/SKILL.md) | 開発依頼を、要求・設計判断・受入条件・必要な実行ループが対応するプロンプトに整える。[導入・使い方](docs/prompt-improver-saburo.md) |
| [`engineering-delivery-shiro`（開発実行四郎）](skills/engineering-delivery-shiro/SKILL.md) | 現状調査、設計、最小実装、外部Verifier、必要な反復、レビュー、運用引継ぎまで進める |

## 使い方

- [Cursor・Codex共通の導入手順](docs/cursor-quickstart.md)：1つの配置先、ドライラン、重複チェック、Cloud Agentsの扱い。
- [発火と意図の確認表](docs/activation-checks.md)：5スキルの使い分け、明示呼出、自動選択、実行境界。

### Cursorでプロンプト改善太郎を使う

`skills/prompt-optimizer/` をフォルダーごと、作業プロジェクトの `.agents/skills/prompt-optimizer/`（Cursor専用なら `.cursor/skills/prompt-optimizer/`）へ配置します。Agentの `/` メニューから `prompt-optimizer` を選び、改善したい原案を渡してください。

[Cursor向けの導入手順・使用例・確認範囲](docs/cursor-prompt-optimizer.md)を参照してください。Loop Engineeringの考え方と、2026-12-29に再確認した配置・発火仕様を反映しています。配布版の構造と内容を検証し、Cursor実機での動作確認は未実施です。

### 1. リポジトリを取得する

```sh
git clone https://github.com/oki710/ai-skills-library.git
cd ai-skills-library
```

### 2. 必要なスキルを共通パスへコピーする

Cursor・Codex・Gemini CLIで共有する場合は、プロジェクトに1組だけ配置します。以下のスクリプトは既定でドライランです。確認後に `--apply` を加えてください。

```sh
python scripts/install_skills.py --project /path/to/project prompt-optimizer prompt-improver-saburo engineering-delivery-shiro
```

Windows PowerShellでも同じコマンドを使用でき、`--project` に既存のプロジェクトのパスを引用符付きで指定します。ユーザー領域に置く場合は下記の手動例を使用します（既存フォルダとの差分・重複を確認してからコピーすること）。

このリポジトリの `skills/` は配布用の正本です。Cursor・Codex・Gemini CLIの共通パスとして使える `.agents/skills/` へ、必要なスキルだけをコピーします。

macOS / Linux:

```sh
mkdir -p ~/.agents/skills
# 既存フォルダーがある場合はコピーせず、差分を点検する
if [ ! -e ~/.agents/skills/japanese-text-editor ] && [ ! -L ~/.agents/skills/japanese-text-editor ]; then
  cp -R skills/japanese-text-editor ~/.agents/skills/
fi
```

Windows PowerShell:

```powershell
$userProfile = [Environment]::GetFolderPath('UserProfile')
New-Item -ItemType Directory -Force "$userProfile\.agents\skills" | Out-Null
$destination = Join-Path $userProfile '.agents\skills\japanese-text-editor'
if (-not (Test-Path -LiteralPath $destination)) {
    Copy-Item -Recurse -LiteralPath 'skills\japanese-text-editor' -Destination $destination
}
```

ほかの配置方法と対応範囲は、[互換性ガイド](docs/compatibility.md)をご覧ください。

### Cursorで添削次郎を使う

[導入ガイド](docs/cursor-tensaku-jiro.md)から、Skill版または手動Rule版を選べます。2026-12-29にCursorのSkills配置・発火仕様を再確認し、必要時の呼び出し、継続添削用Custom Mode、対象範囲の限定に対応しています。Cursor実機での動作は未検証です。

## 新しいスキルを作る

1. [`templates/skill-template`](templates/skill-template/SKILL.md) を `skills/<skill-name>/` へコピーします。
2. フォルダ名とfrontmatterの `name` を同じ名前へ変更します。
3. `description` に、スキルの用途と呼び出す場面を書きます。
4. 本文に必要な手順、制約、出力形式、例を記載します。
5. 検証を実行します。

スキル名は、英小文字、数字、ハイフンだけを使います。詳細は[コントリビューションガイド](CONTRIBUTING.md)をご覧ください。

## 検証

Python 3.10以降を使用します。外部パッケージは不要です。

```sh
python scripts/validate_skills.py skills templates/skill-template
python -m unittest discover -s tests -v
```

検証では、必須frontmatter、名前、フォルダ名との一致、descriptionの長さ、本文の有無、参照資料、手動Ruleとの内容一致、新規配置時の原本一致と既存配置保護を確認します。同じ検証は、pushとpull requestのGitHub Actionsでも実行されます。

## 公開時の安全ルール

- トークン、APIキー、パスワード、秘密鍵をコミットしません。
- 実在する内部ホスト名、IPアドレス、アカウント、個人用パスを例に使いません。
- 公開できない運用手順を、値だけ伏せて転載しません。
- 汎用化できる判断方法だけを公開し、環境固有の設定はprivateリポジトリで管理します。

脆弱性や秘密情報の混入を見つけた場合は、公開Issueを作成せず、[SECURITY.md](SECURITY.md)に従ってください。

## ライセンス

[MIT License](LICENSE)です。
