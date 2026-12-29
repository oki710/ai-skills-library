# Cursor・Codex で同じスキルを使う

仕様確認日：2026-12-29。配布物は既存5スキルのソースです。ローカル実機のCursorやCloud Agentsでの自動選択は未検証です。

## 導入（推奨）

1. このライブラリを取得し、作業対象のプロジェクトルートを決めます。
2. Python 3.10以降でドライランを実行し、コピーするスキルと配置先を確認します。

```sh
python scripts/install_skills.py --project /path/to/project --all
```

Windows PowerShellではパスを明示します（例は架空です）。

```powershell
python scripts/install_skills.py --project "C:\path\to\project" --all
```

3. 変更を確認したら同じコマンドに `--apply` を加えます。5つ全部でなく、必要な識別名だけを指定できます。

```sh
python scripts/install_skills.py --project /path/to/project --apply prompt-optimizer prompt-improver-saburo engineering-delivery-shiro
```

既定の配布先はプロジェクトの `.agents/skills/` です。参照資料とCodex用の補助メタデータも含めてコピーし、読戻し照合します。既存ファイルは更新・削除せず、同名の異なるコピー、旧四郎ID、添削次郎の手動Ruleを検出した場合は全件を新規配置せず停止します。プロジェクトルートとユーザー領域の主要なskillsフォルダをチェックします。サブフォルダ、プラグイン、組織設定などは自動検査の対象外なので実画面でも確認してください。コピー中に別の変更を行わないでください。途中でI/Oエラーが出た場合は、新規作成先だけを点検してから再実行します。リンクや資格情報を含み得る典型的なファイル名も拒否しますが、本文全体の秘密情報検査は別途必要です。

Cursor専用のコピーが必要な場合は、`--layout cursor` を指定します。`.agents/skills/` と `.cursor/skills/` に同じものを置かないでください。元の `skills/` は配布正本であり、直接自動検出する場所ではありません。

## 運用：手順・規約・発火を分ける

| 用途 | 置く場所 | 発火 |
|---|---|---|
| プロジェクト全体の必要最低限の規約 | `AGENTS.md` | 対象ディレクトリ。子ディレクトリでの具体的規約を尊重 |
| ファイル固有の規約 | `.cursor/rules/*.mdc` | `alwaysApply: false` とファイルパターン `globs` |
| 文脈に合うときだけ読むCursor規約 | `.cursor/rules/*.mdc` | 説明を持ち、`alwaysApply: false` |
| 再利用する作業手順 | Skill | 通常は依頼に合うとき。明示すると確実に指定できる |
| 同一手順を繰り返す専門チャット | 対応画面のCustom Mode | 選択したセッション全体 |
| 厳密に守る検査 | CI・既存Hook・権限設定 | 実際に構成された機械的条件 |

このライブラリの共通SKILL.mdへ製品固有のトリガーを追加しません。Cursor側で手動呼出に限定したいときは導入先の専用コピーに `disable-model-invocation: true` を加える方法があります。ファイルパターン限定のSkillは `paths` を設定できます。文脈に依存しない汎用スキルに固定パターンは不要です。設定の意味は[公式Skills資料](https://cursor.com/docs/skills)を参照してください。設定したコピーは正本と異なるため、再導入時の差分レビューが必要です。

添削次郎の旧来の手動Rule版は互換用に残しています。Skill版と一緒に導入しません。旧ルール/コマンドを変換する場合、公式の `/migrate-to-skills` は該当する動的ルールとスラッシュコマンドを変換できますが、既存の手動Rule、常時規約、パス規約を機械的に置き換えないでください。旧設定を退避し、候補名・発火範囲・動作を照合して初めて新設定を採用します。専用の手動Ruleは[こちら](cursor-tensaku-jiro.md)。

## クラウドとローカル

プロジェクト内で共有する場合、必要なフォルダーをバージョン管理してクラウド側のcheckoutに含めます。個人端末に置いただけのスキルはクラウドに自動配布されたことにはなりません。Cursorの個人スキル同期の仕様は[公式Skills資料](https://cursor.com/docs/skills)で確認し、設定が利用可能な環境だけで使用してください。公開・チーム配布・同期のアクセス範囲を確認し、秘密値や本番接続をスキルに含めません。

Codexは `.agents/skills/` の配置を読み、CLI/IDEの `$skill-name` や `/skills`、ChatGPTのスキル選択から明示指定できます。自動選択の条件は製品と版で異なるため、重要な作業は明示指定します。ChatGPTクラウドとCursorの環境・アカウント・権限は別です。

## 実機の受入チェック

1. Cursorを対象プロジェクトで開き、CustomizeのSkills一覧とチャットの `/` メニューを確認します。見つからなければファイルの配置・名前・対象ワークスペース・端末の版を確認します。
2. Codexでもスキル選択候補を確認し、必要なら再起動します。
3. [発火と意図の確認表](activation-checks.md)に沿い、実機で明示指定と自動選択を分けて試します。
4. Cloud Agentは新しいタスクから同じテストを行います。ローカル成功だけで同じ結果と判断しません。
5. 生成された成果物と差分を読み返します。事前に許可されていないpush・外部送信・本番変更や有料APIを使わないことを確認します。

公式資料：[Cursor Skills](https://cursor.com/docs/skills)・[Cursor Rules](https://cursor.com/docs/rules)・[Codex Skills](https://learn.chatgpt.com/docs/build-skills)・[Gemini CLI Skills](https://geminicli.com/docs/cli/skills/)。
