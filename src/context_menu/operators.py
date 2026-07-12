import bpy
from bpy_extras.io_utils import ExportHelper
from ..common.export_utils import export_collections, save_settings_to_json

# 機能概要
# 出力先フォルダを選択するダイアログを表示し、設定を保存するオペレーター
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# なし
# 戻り値：なし
class OBJECT_OT_set_export_folder(bpy.types.Operator, ExportHelper):
    bl_idname = "object.set_export_folder"
    bl_label = "Set Export Folder"
    bl_description = "Set the folder where collections will be exported"
    
    filename_ext = ""
    use_filter_folder = True
    filepath: bpy.props.StringProperty(
        name="Folder Path",
        description="Select folder for export",
        maxlen=1024,
        subtype='DIR_PATH',
    )
    
    def execute(self, context):
        import os
        filepath = self.filepath
        
        # ExportHelper with DIR_PATH sometimes appends a dummy filename (e.g. "untitled")
        if not os.path.isdir(filepath):
            filepath = os.path.dirname(filepath)
            
        # 可能な場合は相対パスに変換する
        if bpy.data.is_saved:
            try:
                filepath = bpy.path.relpath(filepath)
            except ValueError:
                pass
                
        # Update settings
        context.scene.collection_exporter_settings.export_dir = filepath
        # Save to JSON
        save_settings_to_json(filepath)
        self.report({'INFO'}, f"Export folder set to: {filepath}")
        return {'FINISHED'}

# 機能概要
# 選択中の全コレクションを一括で別ファイルとして出力するオペレーター
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# なし
# 戻り値：なし
class OBJECT_OT_export_selected_collections(bpy.types.Operator):
    bl_idname = "object.export_selected_collections"
    bl_label = "Export Object(s)"
    bl_description = "Export selected collections to separate blend files"
    
    def execute(self, context):
        # Outlinerで選択中の要素（コレクション）を取得
        collections = getattr(context, "selected_ids", [])
        collections = [item for item in collections if isinstance(item, bpy.types.Collection)]
        
        if not collections:
            self.report({'WARNING'}, "No collections selected")
            return {'CANCELLED'}
            
        success, message, need_folder_setup = export_collections(context, collections)
        
        if need_folder_setup:
            self.report({'WARNING'}, message)
            bpy.ops.object.set_export_folder('INVOKE_DEFAULT')
            return {'CANCELLED'}
            
        if not success:
            self.report({'ERROR'}, message)
            return {'CANCELLED'}
            
        self.report({'INFO'}, message)
        return {'FINISHED'}
