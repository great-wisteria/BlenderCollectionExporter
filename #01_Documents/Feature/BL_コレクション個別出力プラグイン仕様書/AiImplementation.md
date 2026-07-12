# AI実装計画書: BL_コレクション個別出力プラグイン

## 実装ステップとチェックリスト

- [ ] 1. プロジェクト構成のセットアップ
  - `src/` ディレクトリ配下に `__init__.py` 等のモジュールファイルを配置。
- [ ] 2. プロパティ定義 (`src/properties.py`)
  - [ ] `ExportCollectionItem` クラスの実装。
  - [ ] `ExportPluginSettings` クラスの実装（コレクションリスト保持）。
- [ ] 3. UIの構築 (`src/ui.py`)
  - [ ] 3Dビューポートのサイドバーに `VIEW3D_PT_collection_export` パネルを作成。
  - [ ] コレクション追加・削除ボタンのUIを配置。
- [ ] 4. オペレーターの実装 (`src/operators.py`)
  - [ ] `OBJECT_OT_add_export_collection`: 選択・指定したコレクションをリストへ追加。
  - [ ] `OBJECT_OT_remove_export_collection`: リストからコレクションを削除。
  - [ ] `OBJECT_OT_manual_export`: エクスポートを手動実行するオペレーター。
- [ ] 5. エクスポート処理の中核実装 (`src/exporter.py`)
  - [ ] 指定されたコレクションの情報を個別の.blendファイルに書き出す処理の実装。
  - [ ] `bpy.data.libraries.write` を使用して安全に書き出す。
- [ ] 6. 保存時のイベントフック処理 (`src/handlers.py`)
  - [ ] `bpy.app.handlers.save_post` または `save_pre` に `on_save_handler` を登録。
  - [ ] Ctrl+S実行時に、エクスポート処理を自動でキックする。
- [ ] 7. プラグインのエントリポイント統合 (`src/__init__.py`)
  - [ ] 全モジュールのクラスを登録・解除する `register` / `unregister` 関数を実装。

## 注意事項・制約
- **コーディング規約**: 実装の開始前には必ず `.agents/rules/coding-style.md` を確認し、ファイルの冒頭コメントや命名規則を遵守すること。
- **Gitコミット**: 作業の節目で `.agents/rules/git-style.md` に沿ったコミットメッセージを用いてコミットすること。
