# コレクション個別出力プラグイン - AI実装計画書 [VR001ID001-01]

## 1. 対象要求ID
- `VR001ID001-01`: コレクション個別出力プラグイン（全体機能）

## 2. 実装ステップ・タスク一覧

本実装は、仕様書の要件定義に従い、以下のステップで進める。

### Step 1: エントリーポイントの作成 (基盤構築)
- [x] `src/__init__.py` の作成
  - プラグイン情報（`bl_info`）の定義。
  - 各モジュールのクラスをインポートし、`register` / `unregister` 関数で一括登録する処理のスケルトン作成。
  - ロード時にJSONから設定を復元するハンドラーの登録機構。

### Step 2: 基礎モジュールと設定管理の実装 (出力設定の管理)
- [x] `src/common/__init__.py` の作成
- [x] `src/common/properties.py` の実装
  - `ExportPluginSettings` (PropertyGroup): 出力先パス `export_dir` を保持するプロパティ群。
- [x] `src/common/export_utils.py` の作成とJSONロード/セーブ処理の実装
  - Blenderの `bpy.data.texts` を利用し、`BlenderCollectionExporterSetting.json` の読み書きを行う関数。
  - 絶対パス/相対パス（`//`）を相互変換して保存する処理。

### Step 3: エクスポート処理の実装 (個別ファイルのエクスポート処理)
- [ ] `src/common/export_utils.py` へエクスポート関数の追加
  - `export_collections(collections)`: 選択されたコレクション群を受け取り、それぞれ独立した `.blend` ファイルとして `bpy.data.libraries.write` で書き出す。
  - 保存前チェック（ファイルが未保存の場合は保存を促すエラー）。
  - 出力ファイル名の特殊文字（`\ / : * ? " < > |`）を `_` に置換するサニタイズ処理。
  - 同名ファイルが存在する場合は上書き。
  - フォルダが存在しない場合はエラーを返し、設定画面を再表示させるフラグを返す。

### Step 4: UI・コンテキストメニューの実装 (コンテキストメニューからの個別出力)
- [ ] `src/context_menu/__init__.py` の作成
- [ ] `src/context_menu/operators.py` の実装
  - `OBJECT_OT_set_export_folder`: 出力先フォルダを選択するダイアログ（`ExportHelper`）を表示し、設定を保存するオペレーター。
  - `OBJECT_OT_export_selected_collections`: 選択中の全コレクションを一括で別ファイルとして出力するオペレーター。
- [ ] `src/context_menu/handlers.py` の実装
  - アウトライナーの右クリックメニュー（`OUTLINER_MT_collection`）の末尾に、上記のオペレーターを呼び出す「Collection Exporter」サブメニューを描画する処理（`draw_collection_context_menu`）。

## 3. 実装時の注意点 (AIルール)
- 常に `.agents/rules/coding-style.md` を参照し、docstringや来歴等のコメントフォーマットを遵守すること。
- 未保存状態でのエクスポート時は明確なエラーメッセージ「You need to save blend file first」を出力すること。
- 指定されたディレクトリが存在しない場合は、`OBJECT_OT_set_export_folder` オペレーターを自動的に呼び出す処理を入れること。
