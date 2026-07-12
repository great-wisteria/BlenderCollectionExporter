import bpy
from ..common.export_utils import export_collections, save_settings_to_json

# 機能概要
# 出力先フォルダを選択するダイアログを表示し、設定を保存するオペレーター
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# - [VR001ID001-02] コレクション毎のパス設定と複数選択対応
# 引数
# なし
# 戻り値：なし
class OBJECT_OT_set_export_folder(bpy.types.Operator):
    bl_idname = "object.set_export_folder"
    bl_label = "Change Export Folder"
    bl_description = "Set the folder where collections will be exported"
    
    directory: bpy.props.StringProperty(
        name="Folder Path",
        description="Select folder for export",
        maxlen=1024,
        subtype='DIR_PATH',
    )
    
    def invoke(self, context, event):
        import os
        import json
        
        filepath = ""
        collections = [item for item in getattr(context, "selected_ids", []) if isinstance(item, bpy.types.Collection)]
        
        # 選択中コレクションのパスが設定済みか確認
        if collections:
            text_data = bpy.data.texts.get("BlenderCollectionExporterSetting.json")
            if text_data:
                try:
                    content = text_data.as_string()
                    if content.strip():
                        settings = json.loads(content)
                        if collections[0].name in settings:
                            filepath = bpy.path.abspath(settings[collections[0].name])
                except Exception:
                    pass
                    
        # 未設定時やファイル未保存時の初期パスロジック
        if not filepath:
            if bpy.data.is_saved and bpy.data.filepath:
                filepath = bpy.path.abspath("//")
            else:
                filepath = os.path.expanduser("~/Documents")
                # Windowsでドキュメントフォルダが存在しないなどの例外対策
                if not os.path.exists(filepath):
                    filepath = os.path.expanduser("~")
                    
        # フォルダとして確実に認識させるため末尾にスラッシュ等を付与
        if not filepath.endswith(os.sep) and not filepath.endswith(os.altsep or os.sep):
            filepath += os.sep
            
        self.directory = filepath
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}
    
    def execute(self, context):
        import os
        filepath = self.directory
        
        # 可能な場合は相対パスに変換する
        if bpy.data.is_saved:
            try:
                filepath = bpy.path.relpath(filepath)
            except ValueError:
                pass
                
        collections = [item for item in getattr(context, "selected_ids", []) if isinstance(item, bpy.types.Collection)]
        if not collections:
            self.report({'WARNING'}, "No collections selected")
            return {'CANCELLED'}
            
        # Save to JSON for all selected collections
        save_settings_to_json([col.name for col in collections], filepath)
        self.report({'INFO'}, f"Export folder set for {len(collections)} collection(s)")
        return {'FINISHED'}

# 機能概要
# 選択中の全コレクションを一括で別ファイルとして出力するオペレーター
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# - [VR001ID001-02] コレクション毎のパス設定と複数選択対応
# 引数
# なし
# 戻り値：なし
class OBJECT_OT_export_selected_collections(bpy.types.Operator):
    bl_idname = "object.export_selected_collections"
    bl_label = "Export Collection(s)"
    bl_description = "Export selected collections to separate blend files"
    
    def execute(self, context):
        # Outlinerで選択中の要素（コレクション）を取得
        collections = getattr(context, "selected_ids", [])
        collections = [item for item in collections if isinstance(item, bpy.types.Collection)]
        
        if not collections:
            self.report({'WARNING'}, "No collections selected")
            return {'CANCELLED'}
            
        success, message = export_collections(context, collections)
        
        if not success:
            # 致命的なエラーはERROR、一部スキップによる警告はWARNINGで出す
            if "Export aborted" in message or "You need to save" in message:
                self.report({'ERROR'}, message)
            else:
                self.report({'WARNING'}, message)
            return {'CANCELLED'}
            
        self.report({'INFO'}, message)
        return {'FINISHED'}
