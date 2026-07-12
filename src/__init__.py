# 機能概要
# コレクション個別出力プラグインのエントリーポイント
# プラグインの登録・解除および初期化処理を行う
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# なし
# 戻り値：なし

import bpy
from .common.properties import ExportPluginSettings
from .context_menu.operators import OBJECT_OT_set_export_folder, OBJECT_OT_export_selected_collections
from .context_menu.handlers import COLLECTION_MT_exporter_submenu, draw_collection_context_menu

bl_info = {
    "name": "Blender Collection Exporter",
    "author": "Development Team",
    "version": (1, 0, 0),
    "blender": (4, 5, 0),
    "location": "Outliner > Context Menu",
    "description": "Exports selected collections into separate blend files",
    "warning": "",
    "doc_url": "",
    "category": "Import-Export",
}

classes = (
    ExportPluginSettings,
    OBJECT_OT_set_export_folder,
    OBJECT_OT_export_selected_collections,
    COLLECTION_MT_exporter_submenu,
)

# 機能概要
# プラグインの各クラスをBlenderに登録する
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# なし
# 戻り値：なし
def register() -> None:
    for cls in classes:
        bpy.utils.register_class(cls)
        
    bpy.types.Scene.collection_exporter_settings = bpy.props.PointerProperty(type=ExportPluginSettings)
    bpy.types.OUTLINER_MT_collection.append(draw_collection_context_menu)

# 機能概要
# プラグインの各クラスの登録を解除する
# 来歴
# - [VR001ID001-01] コレクション個別出力プラグイン
# 引数
# なし
# 戻り値：なし
def unregister() -> None:
    bpy.types.OUTLINER_MT_collection.remove(draw_collection_context_menu)
    del bpy.types.Scene.collection_exporter_settings
    
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()
