import bpy

# 機能概要
# プラグイン全体の設定（出力先パスなど）をBlenderのメモリ上で保持するプロパティ群
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# なし
# 戻り値：なし
class ExportPluginSettings(bpy.types.PropertyGroup):
    export_dir: bpy.props.StringProperty(
        name="Export Folder",
        description="Path to the directory where collections will be exported",
        default="//BlenderCollectionExporter",
        subtype='DIR_PATH'
    )
