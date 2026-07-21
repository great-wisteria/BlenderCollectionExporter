import bpy
import json
import os
import re

SETTING_TEXT_NAME = "BlenderCollectionExporterSetting.json"

# 機能概要
# 設定情報をBlenderのTextデータブロックにJSON形式で保存する。
# 手動編集などで破損していた場合は空の設定にリセットしてから更新する。
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# - [VR001ID001-02] コレクション毎のパス設定と複数選択対応
# 引数
# collection_names：保存対象のコレクション名のリスト
# export_dir：保存するエクスポート先のディレクトリパス
# 戻り値：なし
def save_settings_to_json(collection_names: list, export_dir: str) -> None:
    text_data = bpy.data.texts.get(SETTING_TEXT_NAME)
    settings = {}
    
    if not text_data:
        text_data = bpy.data.texts.new(SETTING_TEXT_NAME)
    else:
        try:
            content = text_data.as_string()
            if content.strip():
                settings = json.loads(content)
        except Exception:
            # 破損時は空の設定にリセット
            settings = {}
            
    for name in collection_names:
        settings[name] = export_dir
        
    text_data.clear()
    text_data.write(json.dumps(settings, indent=4))

# 機能概要
# 指定したコレクション専用の出力パスをJSONから取得する。
# 未設定時や取得失敗時はデフォルトパスを返す。
# 来歴
# - [VR001ID001-02] コレクション毎のパス設定と複数選択対応
# 引数
# col_name：対象のコレクション名
# 戻り値：JSONから読み込んだ出力先パスの文字列。
def get_collection_export_path(col_name: str) -> str:
    text_data = bpy.data.texts.get(SETTING_TEXT_NAME)
    default_path = "//BlenderCollectionExporter"
    if not text_data:
        return default_path
        
    try:
        content = text_data.as_string()
        if not content.strip():
            return default_path
        settings = json.loads(content)
        return settings.get(col_name, default_path)
    except Exception:
        return default_path

# 機能概要
# 相対パスと絶対パスを考慮して、最終的な出力先ディレクトリの絶対パスを解決する
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# blend_file_path：現在のblendファイルの絶対パス
# export_dir：設定に保存されている出力先ディレクトリパス
# 戻り値：解決された出力先の絶対パス
def resolve_export_path(blend_file_path: str, export_dir: str) -> str:
    # bpy.path.abspath は // から始まる相対パスを現在のblendファイルのパスを基準に絶対パスへ変換する
    return os.path.abspath(bpy.path.abspath(export_dir))

# 機能概要
# 指定されたコレクションとその子コレクション、およびそれらに含まれる全オブジェクトのセットを取得する
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# col：対象のコレクション
# 戻り値：コレクションとオブジェクトを含む set
def get_all_collections_and_objects(col) -> set:
    datablocks = set()
    datablocks.add(col)
    for obj in col.objects:
        datablocks.add(obj)
        # オブジェクトの実体データ（メッシュ、カーブ等）を含める
        if obj.data:
            datablocks.add(obj.data)
        # マテリアルを含める
        if hasattr(obj, "material_slots"):
            for slot in obj.material_slots:
                if slot.material:
                    datablocks.add(slot.material)
    for child in col.children:
        datablocks.update(get_all_collections_and_objects(child))
    return datablocks

# 機能概要
# 指定されたコレクション群をそれぞれ独立した .blend ファイルとして出力する。
# エラー発生時は中断せずスキップし、最後にまとめて報告する。
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# - [VR001ID001-02] コレクション毎のパス設定と複数選択対応
# - [VR002ID001-01] クラッシュ回避処理の実装
# - [VR002ID002-01] エラー処理の抜け漏れ対応
# 引数
# context：Blenderのコンテキスト
# collections：出力対象となるコレクションのリスト（bpy.types.Collection のリスト）
# 戻り値：(処理結果(bool), メッセージ(str)) のタプル
def export_collections(context, collections) -> tuple[bool, str]:
    blend_file_path = bpy.data.filepath
    if not blend_file_path:
        return False, "You need to save blend file first"
        
    # 重複ファイル名のチェック（大文字小文字の違いによる上書き消失防止）
    safe_names = {}
    for col in collections:
        safe_name = re.sub(r'[\\/:*?"<>|]', '_', col.name)
        lower_name = safe_name.lower()
        if lower_name in safe_names:
            return False, f"Export aborted: Name collision detected between '{col.name}' and '{safe_names[lower_name]}'."
        safe_names[lower_name] = col.name
    
    errors = []
    success_count = 0
    
    for col in collections:
        try:
            export_dir = get_collection_export_path(col.name)
            resolved_dir = resolve_export_path(blend_file_path, export_dir)
            
            if not os.path.exists(resolved_dir):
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
                # 【追加】アクティブシーン復元のフェイルセーフ (VR002ID002-01)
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
            
    if errors:
        error_msg = "\n".join(errors)
        return False, f"Exported {success_count} collections with errors:\n{error_msg}"
        
    return True, f"Successfully exported {success_count} collections."
