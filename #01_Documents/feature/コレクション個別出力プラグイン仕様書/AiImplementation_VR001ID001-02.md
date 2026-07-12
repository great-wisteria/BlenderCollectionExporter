# コレクション個別出力プラグイン - AI実装計画書 [VR001ID001-02]

## 1. 対象要求ID
- `VR001ID001-02`: コレクション毎のパス設定と複数選択対応

## 2. 実装ステップ・タスク一覧

本実装は、仕様書の要件定義（VR001ID001-02）に従い、以下のステップで進める。

### Step 1: JSONデータ構造とパス管理処理の改修
- [ ] `src/common/export_utils.py` の改修
  - 既存の `{ "export_dir": "path" }` という構造を廃止し、`{ "CollectionName1": "path1", "CollectionName2": "path2" }` のようにコレクション名ごとのパスを保持する形式に変更する。
  - `save_settings_to_json` を改修し、受け取った複数の対象コレクションに対して一括でJSON内のパス（辞書のキー）を更新・保存できるようにする。JSONが手動編集などで破損していた場合は、パース失敗として空の設定 `{}` にリセットしてから上書き保存する。
  - `load_settings_from_json` を廃止・改修し、コレクション名を受け取ってそのコレクション専用のパス（未設定時はデフォルトパス `//BlenderCollectionExporter`）を返す `get_collection_export_path(col_name)` などの関数を新設する。
- [ ] `src/common/properties.py` および `src/__init__.py` の改修（不要な共通設定の削除）
  - 個別設定への移行に伴い、`ExportPluginSettings` (`export_dir`) の定義を廃止（ファイルごと削除）。
  - `src/__init__.py` 内の `load_exporter_settings` ハンドラーおよび `ExportPluginSettings` の登録・解除処理をすべて削除する。

### Step 2: 複数選択・個別パス出力への対応
- [ ] `src/common/export_utils.py` の `export_collections` 関数改修
  - エクスポート処理開始前に、対象コレクションの出力ファイル名（禁則文字置換後の名前の小文字 `safe_name.lower()`）をチェックし、重複しているものがあれば「同名のコレクションが存在します」とエラーを返し全体を即時中断する処理を追加する（Windows等での上書き消失防止）。
  - 共通設定から `export_dir` を取得する処理を廃止し、ループ内の `for col in collections:` の中で `get_collection_export_path(col.name)` を呼び出し、各コレクションごとに独立して出力先ディレクトリを解決（作成・出力）するロジックに変更する。
  - いずれかの出力でエラー（フォルダ作成失敗など）が発生しても `return False` で全体処理を中断せず、エラーメッセージをリストに保持して `continue` で次のコレクション処理を継続する。ループ完了後、エラーがあった場合はそれをまとめて報告する。
  - エラー時にフォルダ設定ダイアログを自動で呼び出す仕組み（`need_folder_setup` フラグの返却）を廃止する。

### Step 3: UI・コンテキストメニューの改修
- [ ] `src/context_menu/handlers.py` の改修
  - メニューのテキストを変更する。
    - `Export Object(s)` → `Export Collection(s)`
    - `Set Export Folder` → `Change Export Folder`
- [ ] `src/context_menu/operators.py` の改修
  - `OBJECT_OT_export_selected_collections` の `bl_label` を "Export Collection(s)" に変更し、自動ダイアログ呼び出し処理を削除してスキップされたエラー分を Warning などで通知するようにする。
  - `OBJECT_OT_set_export_folder` の `bl_label` を "Change Export Folder" に変更。
  - `OBJECT_OT_set_export_folder` の `invoke` メソッドを追加/改修し、ファイルブラウザを開く前の `self.directory` の初期値を設定する。選択中の先頭コレクションのパスが設定済みの場合はそのパス、未設定時は現在のblendファイルのフォルダ（`//` の絶対パス）、ファイル未保存時などは `os.path.expanduser("~/Documents")` などのWindowsドキュメントフォルダを指定して開くようにする。
  - `OBJECT_OT_set_export_folder` の `execute` メソッド内で、アウトライナー上の選択コレクション（`context.selected_ids`）を取得し、選択されているすべてのコレクションに対して、入力されたパスを一括適用（保存）するように改修する。

## 3. 実装時の注意点 (AIルール)
- 常に `.agents/rules/coding-style.md` を参照し、docstringや来歴等のコメントフォーマットを遵守すること。
- （重要）コレクションの複数選択状態は `context.selected_ids` から `isinstance(item, bpy.types.Collection)` をフィルタリングして取得すること（`export_selected_collections` と同等のロジック）。
- デフォルトパスの指定時や未設定時は、安全な場所として引き続き `//BlenderCollectionExporter` を使用すること。
