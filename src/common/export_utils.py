import bpy
import json
import os
import re

SETTING_TEXT_NAME = "BlenderCollectionExporterSetting.json"

# 機能概要
# 設定情報をBlenderのTextデータブロックにJSON形式で保存する
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# export_dir：保存するエクスポート先のディレクトリパス
# 戻り値：なし
def save_settings_to_json(export_dir: str) -> None:
    settings = {
        "export_dir": export_dir
    }
    
    text_data = bpy.data.texts.get(SETTING_TEXT_NAME)
    if not text_data:
        text_data = bpy.data.texts.new(SETTING_TEXT_NAME)
    
    text_data.clear()
    text_data.write(json.dumps(settings, indent=4))

# 機能概要
# BlenderのTextデータブロックからJSON形式の設定情報を読み込む
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# なし
# 戻り値：JSONから読み込んだ出力先パスの文字列。未設定時はデフォルトパスを返す
def load_settings_from_json() -> str:
    text_data = bpy.data.texts.get(SETTING_TEXT_NAME)
    if not text_data:
        return "//BlenderCollectionExporter"
    
    try:
        content = text_data.as_string()
        settings = json.loads(content)
        return settings.get("export_dir", "//BlenderCollectionExporter")
    except Exception as e:
        print(f"Failed to load settings: {e}")
        return "//BlenderCollectionExporter"

# 機能概要
# 相対パスと絶対パスを考慮して、最終的な出力先ディレクトリの絶対パスを解決する
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# blend_file_path：現在のblendファイルの絶対パス
# export_dir：設定に保存されている出力先ディレクトリパス
# 戻り値：解決された出力先の絶対パス
def resolve_export_path(blend_file_path: str, export_dir: str) -> str:
    if export_dir.startswith("//"):
        base_dir = os.path.dirname(blend_file_path) if blend_file_path else ""
        if not base_dir:
            return ""
        return os.path.abspath(os.path.join(base_dir, export_dir[2:]))
    
    return os.path.abspath(export_dir)

# 機能概要
# 指定されたコレクション群をそれぞれ独立した .blend ファイルとして出力する
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# context：Blenderのコンテキスト
# collections：出力対象となるコレクションのリスト（bpy.types.Collection のリスト）
# 戻り値：(処理結果(bool), メッセージ(str), フォルダ設定が必要か(bool)) のタプル
def export_collections(context, collections) -> tuple[bool, str, bool]:
    blend_file_path = bpy.data.filepath
    if not blend_file_path:
        return False, "You need to save blend file first", False
        
    export_dir = context.scene.collection_exporter_settings.export_dir
    resolved_dir = resolve_export_path(blend_file_path, export_dir)
    
    if not os.path.exists(resolved_dir):
        return False, f"Directory does not exist: {resolved_dir}", True
        
    for col in collections:
        # ファイル名として使用できない特殊文字をアンダースコアに置換
        safe_name = re.sub(r'[\\/:*?"<>|]', '_', col.name)
        target_filepath = os.path.join(resolved_dir, f"{safe_name}.blend")
        
        try:
            # {col} を渡すことで、対象コレクションと依存するオブジェクト群が書き出される
            bpy.data.libraries.write(target_filepath, {col})
        except Exception as e:
            return False, f"Failed to export {col.name}: {str(e)}", False
            
    return True, "Export completed successfully", False
