# Blender 5.2.xクラッシュ回避 - AI実装計画書 [VR002ID001-01]

## 1. 対象要求ID
- `VR002ID001-01`: クラッシュ回避処理の実装

## 2. 目的
Blender 5.2.xでコレクションのエクスポートを実行した際、新規作成したばかりの非アクティブなシーンの ViewLayer が初期化されていないことによる `BKE_view_layer_copy_data` 内部のクラッシュ (`EXCEPTION_ACCESS_VIOLATION`) を防ぐ。

## 3. 実装ステップ・タスク一覧

本実装は、仕様書の要件定義（VR002ID001-01）に従い、以下のステップで進める。

### Step 1: ViewLayerの強制初期化処理の実装
- [x] `src/common/export_utils.py` の `export_collections` の改修
  - `temp_scene` 作成直後に現在のアクティブシーン（`original_scene`）を退避する処理を追加する（背景モード実行などを考慮し `getattr(context, "window", None)` で存在チェックを行う）。
  - `context.window` が存在する場合のみ、`context.window.scene` を `temp_scene` に一時的に切り替え、`context.evaluated_depsgraph_get().update()` を呼び出してシーンの ViewLayer を強制初期化する。
  - `bpy.data.libraries.write` の完了後（`finally` ブロック内）、切り替えていたアクティブシーンを `original_scene` に確実に戻す処理を追加する。
- [x] コーディング規約（`coding-style.md`）への準拠
  - 関数のdocstring（来歴）に `- [VR002ID001-01] クラッシュ回避処理の実装` を追記する。

## 4. 変更後のコードイメージ
```python
        temp_scene = bpy.data.scenes.new(name=col.name)
        original_scene = context.window.scene if getattr(context, "window", None) else None
        
        try:
            temp_scene.collection.children.link(col)
            
            # 【追加】新規シーンのViewLayer初期化処理 (VR002ID001-01)
            if original_scene:
                context.window.scene = temp_scene
                context.evaluated_depsgraph_get().update()
                
            datablocks = get_all_collections_and_objects(col)
            datablocks.add(temp_scene)
            
            bpy.data.libraries.write(target_filepath, datablocks)
            success_count += 1
        except Exception as e:
            errors.append(f"Failed to export {col.name}: {str(e)}")
        finally:
            # 【追加】アクティブシーンの復元 (VR002ID001-01)
            if original_scene and getattr(context, "window", None):
                if context.window.scene == temp_scene:
                    context.window.scene = original_scene
                    
            bpy.data.scenes.remove(temp_scene)
```

## 5. 実装時の注意点 (AIルール)
- 常に `.agents/rules/coding-style.md` を参照し、docstringや来歴等のコメントフォーマットを遵守すること。
