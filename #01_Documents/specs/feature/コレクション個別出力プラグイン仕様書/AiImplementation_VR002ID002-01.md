# エラー処理の抜け漏れ対応 - AI実装計画書 [VR002ID002-01]

## 1. 対象要求ID
- `VR002ID002-01`: エラー処理の抜け漏れ対応

## 2. 目的
`export_collections` の各コレクション処理において、`try` ブロック開始前の処理（パス解決や一時シーン作成）で予期せぬ例外が発生した際にループ全体がクラッシュする問題を防ぐ。また、`finally` ブロックでの「アクティブシーン復元」が失敗した場合でも「一時シーンの削除」が確実に実行されるようフェイルセーフを設ける。

## 3. 実装ステップ・タスク一覧

本実装は、仕様書の要件定義（VR002ID002-01）に従い、以下のステップで進める。

### Step 1: ループ全体の保護とfinallyブロックの堅牢化
- [x] `src/common/export_utils.py` の `export_collections` の改修
  - コレクションごとの `for` ループ内において、既存の事前処理（`get_collection_export_path`, `resolve_export_path`, `bpy.data.scenes.new`等）を含む一連の処理全体をカバーする大きな `try-except` ブロックで囲む。
  - 事前処理でエラーが発生した場合、`errors.append(...)` で記録し、`continue` で次のコレクション処理へ移行するようにする。
  - `finally` ブロック内で実行している「アクティブシーンの復元処理」自体をネストした `try-except` で囲む。これにより、シーンの復元が失敗しても処理が止まらず、その直後にある `bpy.data.scenes.remove(temp_scene)` が必ず実行されるようにする。
- [x] コーディング規約（`coding-style.md`）への準拠
  - 関数のdocstring（来歴）に `- [VR002ID002-01] エラー処理の抜け漏れ対応` を追記する。

## 4. 変更後のコードイメージ
```python
    for col in collections:
        try:
            export_dir = get_collection_export_path(col.name)
            resolved_dir = resolve_export_path(blend_file_path, export_dir)
            
            if not os.path.exists(resolved_dir):
                # 既存の os.makedirs 処理 (ここもtryで囲まれているが、外側に統合または維持)
                os.makedirs(resolved_dir)
                    
            safe_name = re.sub(r'[\\/:*?"<>|]', '_', col.name)
            target_filepath = os.path.join(resolved_dir, f"{safe_name}.blend")
            
            # 開いた時にオブジェクトがビューポートやアウトライナーに表示されるように、一時的なシーンを作成してリンクする
            temp_scene = bpy.data.scenes.new(name=col.name)
            original_scene = context.window.scene if getattr(context, "window", None) else None
            
            try:
                temp_scene.collection.children.link(col)
                
                # 【追加】新規シーンのViewLayer初期化処理 (VR002ID001-01)
                if original_scene:
                    context.window.scene = temp_scene
                    context.evaluated_depsgraph_get().update()
                    
                # コレクションとその中の全オブジェクトを取得
                datablocks = get_all_collections_and_objects(col)
                # 一時シーンも保存対象に含める
                datablocks.add(temp_scene)
                
                bpy.data.libraries.write(target_filepath, datablocks)
                success_count += 1
            finally:
                # 【追加】アクティブシーンの復元 (VR002ID001-01)
                try:
                    if original_scene and getattr(context, "window", None):
                        if context.window.scene == temp_scene:
                            context.window.scene = original_scene
                except Exception as e:
                    print(f"Failed to restore original scene: {e}")
                        
                # 出力完了後、またはエラー発生時に一時シーンを確実に削除
                bpy.data.scenes.remove(temp_scene)
                
        except Exception as e:
            errors.append(f"Failed to export {col.name}: {str(e)}")
```
※コード全体をより安全な構造にリファクタリングします。

## 5. 実装時の注意点 (AIルール)
- 常に `.agents/rules/coding-style.md` を参照し、docstringや来歴等のコメントフォーマットを遵守すること。
