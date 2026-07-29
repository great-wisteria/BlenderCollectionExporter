# AiImplementation_VR002ID003-01 (プロパティエディター機能)

## 1. 概要
オブジェクトプロパティタブ内に、現在選択中のオブジェクトが属するコレクションを対象とした「Export & Commit」パネルを追加する。コミット履歴の表示はなく、直感的で軽量なUIを構築する。

## 2. 実装ステップ（チェックリスト）

- [ ] **Step 1: データ構造とプロパティの追加**
  - `src/ui/properties.py` (新規または既存) を作成/編集。
  - `Scene` に以下のプロパティを登録する:
    - `commit_message`: `StringProperty` (複数行対応のメッセージ入力用)。
    - `target_collection`: `EnumProperty` (対象コレクション動的生成用のコールバック `get_target_collections` を持つ)。
    - `git_current_branch`: `StringProperty` (UI描画用のキャッシュ用)。
  - `get_target_collections` コールバックの実装:
    - アクティブオブジェクトから親コレクションを遡る。
    - `BlenderCollectionExporterSetting.json` テキストデータブロックをパースし、パス設定が存在するコレクションのみを抽出して返す。

- [ ] **Step 2: Gitユーティリティの実装**
  - `src/utils/git_utils.py` を作成。
  - `is_git_available()`: `git --version` を叩き、実行可能か真偽値を返す。
  - `get_current_branch(cwd)`: 指定ディレクトリで `git branch --show-current` を叩き、ブランチ名を返す。
  - `validate_commit_message(msg)`: メッセージが空欄でないか、無効な文字が含まれていないかチェックする。
  - **重要**: 全ての `subprocess.run` は `creationflags=subprocess.CREATE_NO_WINDOW`（Windows用）を付けて実行し、UIフリーズや黒窓を防ぐこと。

- [ ] **Step 3: Export & Commitオペレーターの実装**
  - `src/operators/export_commit.py` を作成。
  - `EXPORT_OT_export_and_commit` クラスを定義。
  - 処理フロー:
    1. バリデーション (メッセージが空なら `self.report({'ERROR'}, ...)` で `CANCELLED`)。
    2. Blender未保存ならエラー。
    3. 対象コレクションのエクスポート実行（既存の `bpy.ops` 等の処理を呼び出す）。
    4. エクスポート先パス（相対パスなら `bpy.path.abspath` で絶対パス化）からディレクトリ（`cwd`）を抽出。
    5. `subprocess.run` で `git add <file>`。
    6. `subprocess.run` で `git commit -m <msg>`。
    7. 各Gitコマンドの戻り値をチェックし、エラーがあれば `report({'ERROR'})` でキャッチ。
    8. 成功後、`git_current_branch` のキャッシュを更新する。

- [ ] **Step 4: キャッシュ更新処理の実装**
  - `target_collection` の `update` 引数にコールバック関数を指定する。
  - コレクションが切り替わったタイミングでのみ `get_current_branch()` を呼び出し、`scene.git_current_branch` を上書き保存する（drawループ内では絶対に呼ばない）。

- [ ] **Step 5: UIパネルの実装**
  - `src/ui/panel.py` を作成。
  - `EXPORT_PT_source_control(Panel)`:
    - `bl_space_type = 'PROPERTIES'`, `bl_region_type = 'WINDOW'`, `bl_context = "object"`
    - 描画内容:
      - `git_utils.is_git_available()` を `poll` もしくは `draw` の先頭で判定。使えない場合は「Gitが利用できません」の警告ラベルを表示して終了。
      - `prop(scene, "target_collection", text="Target Collection")`
      - `scene.git_current_branch` のラベル表示 (ブランチアイコン `BRANCH` 使用)。
      - `prop(scene, "commit_message", text="")`
      - `operator("export.commit_action", text="Export & Commit", icon='EXPORT')`

- [ ] **Step 6: エントリーポイントの統合**
  - `src/__init__.py` にて、作成したプロパティ、パネル、オペレーターを `register` / `unregister` に追加する。
  - 既存の `BlenderCollectionExporter` の構造と連携・統合させる。

## 3. 実装上の特記事項
- **パフォーマンス（重さ対策）**: `draw` メソッド内で `subprocess` は**絶対に呼び出さない**こと。
- **相対パスの解決**: JSONから取得した出力先パスが `//` から始まる場合は、`bpy.path.abspath` で変換してから作業ディレクトリとして扱う。
