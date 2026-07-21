# GitHubリリース自動化 設定内容

## 1. 概要
### 1.1 背景・課題
手動でアドオンのビルド用バッチ（`build.bat`）を実行し、生成されたZIPファイルをGitHubのReleaseに手動でアップロードする作業が毎度面倒であるため。

### 1.2 目的・解決策
GitHub Actionsを活用し、Gitのタグ（例: `v1.0.0`）をプッシュしたことをトリガーとして以下のフローを自動化します。
1. 自動テストの実行（既存のフロー）
2. `build.bat` を実行しZIPファイルを作成
3. GitHub Releaseの自動作成とZIPファイルのアップロード

また、リリースの説明（リリースノート）については、GitHub標準の「リリースノート自動生成機能（Automated release notes）」を利用します。これにより、前回のリリースからマージされたPull Requestの履歴等を基に、リリースノートが自動作成されます。

## 2. 設定内容
- リポジトリに `v` から始まるタグ（例: `v1.0.0`）がプッシュされた場合にワークフローが実行される。
- テストが成功した場合のみ、ビルド (`build.bat`) が実行される。
- 生成された `Release/BlenderCollectionExporter.zip` がGitHub ReleaseのAssetsとしてアップロードされる。
- GitHub Releaseを作成する際、`generate_release_notes: true` パラメータを指定し、変更履歴（リリースノート）を自動生成する。

## 3. 処理フロー・図解
```mermaid
flowchart TD
    A[タグをPush e.g., v1.0.0] --> B[GitHub Actions起動]
    B --> C[コードのチェックアウト・Python環境構築]
    C --> D[単体テスト・結合テスト実行]
    D -- 失敗 --> E[ワークフロー停止]
    D -- 成功 --> F[build.bat 実行]
    F --> G[ZIPファイル生成]
    G --> H[GitHub Release 自動作成]
    H --> I[リリースノート自動生成 & ZIPアップロード完了]
```

## 4. 対象ファイル
- `.github/workflows/test.yml`
